import tempfile
from pathlib import Path
import sys
import unittest

import numpy as np
import torch

from assets import calendar, solar, pv_candidate, GRID, ROOT, PROJECT
from retrieval import Bank, L,H, Query, ranking, controls
from weather_model import Config, WindowDataset, RAFTWeather, gather, Checkpoints, cross_evaluate, exact_mask, supervised_loss
sys.path.insert(0,str(ROOT/'WP14_LAYER_B'))
from TRAINING_ENTRY import reject_real_fitting

class TestWP14(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(2)
        rng=np.random.default_rng(44)
        cls.n=2600
        cls.p=rng.normal(size=(3000,3))
        cls.w=rng.normal(size=(3000,8))
        cls.c=calendar(3000)
        cls.dataset=WindowDataset(cls.p,cls.w,cls.c,cls.n)
        cls.bank=Bank(cls.p[:cls.n],cls.w[:cls.n],cls.c[:cls.n],mask=exact_mask())
        cls.query=cls.dataset.query(cls.n-L)
        cls.selected=ranking(cls.bank,cls.query,'D6',0)
    def test_windows_availability_and_weather_match(self):
        self.assertEqual(len(self.dataset),self.n-815)
        q,y=self.dataset[0]
        np.testing.assert_array_equal(y,self.p[L:L+H])
        np.testing.assert_array_equal(q.power_history,self.p[:L])
        np.testing.assert_array_equal(q.weather_future_oracle,self.w[L:L+H])
        keys=self.selected.key_ids
        w,c=self.bank.metadata(keys)
        self.assertEqual(w.shape,(20,96,8))
        np.testing.assert_array_equal(w[0],self.w[keys[0]+L:keys[0]+L+H])
        self.assertEqual(c.shape,(20,96,13))
        self.assertTrue(np.all(keys+815<self.n-1))
        self.assertEqual(int(self.bank.legal(self.n-L).sum()),len(self.bank.ids)-1)
    def test_label_isolation_distinct_targets_and_controls(self):
        q=self.query
        p=self.p.copy()
        p[self.n:self.n+H]+=5678
        second=WindowDataset(p,self.w,self.c,self.n).query(q.start)
        a=ranking(self.bank,q,'D6',0)
        b=ranking(self.bank,second,'D6',0)
        np.testing.assert_array_equal(a.key_ids,b.key_ids)
        np.testing.assert_array_equal(a.score,b.score)
        np.testing.assert_array_equal(a.weights(20),b.weights(20))
        self.assertFalse(np.array_equal(a.key_ids,ranking(self.bank,q,'D6',1).key_ids))
        for k,x in controls(self.bank,q,a,5).items():
            self.assertEqual(len(set(x.value_ids)),20)
            self.assertTrue(self.bank.legal(q.start)[x.value_ids].all())
            if k=='NC2':self.assertTrue(np.all(x.key_ids!=x.value_ids))
    def test_mask_reuse_training(self):
        q,_=self.dataset[20]
        ids=self.bank.ids
        s=ranking(self.bank,q,'D1',2,train=True)
        np.testing.assert_array_equal(self.bank.legal(q.start,True),abs(ids-q.start)>=816)
        self.assertTrue(np.all(abs(s.key_ids-q.start)>=816))
    def test_missing_weather_disable(self):
        b=Bank(self.p[:self.n],None,None,mask=exact_mask())
        q=Query(0,self.p[:720],None,None,None)
        self.assertEqual(len(ranking(b,q,'D1',1,train=True).key_ids),20)
        with self.assertRaises(KeyError):ranking(b,q,'D7',1,train=True)
        with self.assertRaises(ValueError):Config('D5',5,oracle=False)
    def test_frozen_pearson_periods(self):
        from wp11_runner import exact_bank
        t=torch.tensor(self.bank.ps,dtype=torch.float32)
        direct=exact_bank(t)
        hist=torch.tensor((self.query.power_history-self.bank.pmean)/self.bank.pscale,
                           dtype=torch.float32)[None]
        q,_=direct.decompose_mg(hist)
        got=direct.periodic_batch_corr(direct.train_data_all_mg.flatten(2),q.flatten(2))
        comps=self.bank.components(self.query)
        for i,g in enumerate(direct.period_num):
            np.testing.assert_allclose(got[i,0].numpy(),comps[f'shared_power_p{g}'],atol=3e-7,rtol=2e-5)
    def fixture(self,cfg,device='cpu'):
        q=self.query
        v,w,audit=gather(self.bank,[q,q],cfg,train=False)
        def t(a):
            return torch.tensor(a,dtype=torch.float32,device=device)
        p=t(np.stack([q.power_history]*2))
        features=dict(value=t(v),weight=t(w),
            w_hist=t(np.stack([q.weather_history]*2)),
            w_oracle=t(np.stack([q.weather_future_oracle]*2)),
            calendar=t(np.stack([q.calendar_future]*2)),cold_state=t(np.zeros((2,20))))
        return p,features,t(self.p[self.n:self.n+96][None].repeat(2,axis=0)),audit
    def test_joint_target_heads_gradient_and_shared(self):
        cfg=Config('D7',5,cold_state=True)
        model=RAFTWeather(cfg)
        p,f,y,a=self.fixture(cfg)
        out=model(p,**f)
        self.assertEqual(out['estimate'].shape,(2,96,3))
        self.assertEqual(out['joint_reference'].shape,(2,3,96,3))
        self.assertEqual(f['value'].shape,(2,3,5,96,3))
        self.assertEqual(len(out['estimate'][...,0:1].shape),3)
        grads=torch.autograd.grad(supervised_loss(out,y),tuple(model.parameters()))
        self.assertTrue(all(torch.isfinite(g).all() and g.abs().sum()>0 for g in grads))
        _,_,audits=gather(self.bank,[self.query],Config('D6',1,shared=True),train=False)
        self.assertEqual(len({tuple(x['key_ids']) for x in audits[0]}),1)
        mixed=Config('D4',20,target_groups=('D4','D4','D0'))
        _,_,audits=gather(self.bank,[self.query],mixed,train=False)
        self.assertEqual([x['group'] for x in audits[0]],['D4','D4','D0'])
    def test_checkpoints_cross_and_gate(self):
        with self.assertRaises(PermissionError):reject_real_fitting()
        cfg=Config('D1',1,oracle=False,historical_weather=False,calendar=False)
        model=RAFTWeather(cfg)
        p,f,y,_=self.fixture(cfg)
        with tempfile.TemporaryDirectory() as tmp:
            checkpoints=Checkpoints(tmp,{'torch':str(torch.__version__),'config':'synthetic'})
            checkpoints.observe(1,model,{'O':1.0,'C':2.0})
            with torch.no_grad():next(model.parameters()).add_(1)
            checkpoints.observe(2,model,{'O':2.0,'C':1.0})
            fp=(p,f,y)
            results=cross_evaluate(checkpoints,model,{'Ordinary Val':fp,'Cold-Val':fp})
            self.assertEqual({(r['slot'],r['epoch'],r['domain']) for r in results},
                {(s,e,d) for s,e in [('O',1),('C',2)] for d in ['Ordinary Val','Cold-Val']})
            self.assertNotEqual(results[0]['rmse'],results[2]['rmse'])
            with self.assertRaises(PermissionError):cross_evaluate(checkpoints,model,{'Final Test':fp})
    def test_pv_and_calendar_fixture(self):
        power=np.array([[1,-1,2],[2,3,3],[4,5,6]])
        out=pv_candidate(power,power[:,1],np.array([5.,0.,3.]))
        np.testing.assert_array_equal(out[:,1],[0,0,5])
        self.assertEqual(self.c[0,7],1)
        self.assertLess(solar(GRID[:1])[0],0)

if __name__=='__main__':unittest.main(verbosity=2)

