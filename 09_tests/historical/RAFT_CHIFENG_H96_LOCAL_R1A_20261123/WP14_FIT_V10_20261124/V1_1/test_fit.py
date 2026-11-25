import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
import torch
from core import Development,Model,H,L,GRID,calendar,PERIODS,N,K,DILATIONS,DECODE,macs
from multiscale import MultiScale
from cache import build,get_cache,query_indices,pack_windows,trajectories
from runner import atomic_save,resume_state,ready_model,configuration,verify_launch,normalized_batch,predict,slot_better
from wp11_runner import exact_bank

def fake(n,total,seed=7):
    rng=np.random.default_rng(seed)
    return Development(rng.normal(size=(total,3)),rng.normal(size=(total,8)),calendar(total),GRID[:total],n)

class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(2)
        cls.a=fake(2600,3000)
        cls.bank=MultiScale(cls.a,'cpu')
        cls.q=np.array([0,111,519])
        cls.cache=build(cls.a,cls.bank,{'Train':cls.q})
    def test_alignment_and_target_free(self):
        p,w,u,c=pack_windows(self.a,self.q)
        np.testing.assert_array_equal(p[1],self.a.power[111:111+720])
        np.testing.assert_array_equal(w[1],self.a.weather[111:111+720])
        np.testing.assert_array_equal(u[1],self.a.weather[111+720:111+816])
        np.testing.assert_array_equal(c[1],self.a.cal[111+720:111+816])
        self.assertEqual(len(query_indices('Train')),24433)
        self.assertEqual(len(query_indices('Ordinary Val')),68)
        self.assertEqual(len(query_indices('Cold-Val')),3)
        with self.assertRaises(PermissionError):query_indices('Final Test')
    def test_upstream_three_scales(self):
        data=self.a
        bank=self.bank
        ids=self.q
        p,_,u,_=pack_windows(data,ids)
        x=bank.tensor((p-bank.ps[0])/bank.ps[1])
        pinned=exact_bank(bank.tensor((data.power[:data.train_rows]-bank.ps[0])/bank.ps[1]))
        native=pinned.retrieve(x,torch.from_numpy(ids),train=True).numpy()
        result=bank.retrieve(p,u,ids,train=True)
        original_scores=pinned.periodic_batch_corr(pinned.train_data_all_mg.flatten(2),
                    pinned.decompose_mg(x)[0].flatten(2))
        allowed=bank.masks(ids,True)
        for i,g in enumerate(PERIODS):
            shared,w=result[i][0]
            target,wt=result[i][1]
            np.testing.assert_array_equal(shared[:,2],target[:,2])
            np.testing.assert_allclose(w[:,2],wt[:,2])
            np.testing.assert_allclose(bank.aggregate(i,shared,w)[:,0],native[i,:,::g],atol=4e-6,rtol=4e-5)
            ref=original_scores[i].masked_fill(~allowed,-torch.inf).topk(K,dim=-1)
            np.testing.assert_array_equal(shared[:,0],ref.indices.numpy())
            np.testing.assert_allclose(w[:,0],(ref.values/.1).softmax(-1).numpy(),atol=2e-7)
            self.assertTrue((np.abs(target-ids[:,None,None])>=816).all())
        self.assertFalse(np.array_equal(result[0][1][0][:,0],result[0][1][0][:,1]))
        self.assertFalse(np.array_equal(result[0][0][0],result[1][0][0]))
    def test_cache_reused(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/'cache.npz'
            x=get_cache(p,self.a,self.bank,{'Train':self.q})
            with patch.object(self.bank,'retrieve',side_effect=AssertionError('reranked')):
                for seed in range(3):
                    y=get_cache(p,self.a,self.bank,{'Train':self.q})
                    for a,b in zip(trajectories('B2',self.bank,x,'Train',np.array([seed])),
                                   trajectories('B2',self.bank,y,'Train',np.array([seed]))):
                        np.testing.assert_array_equal(a,b)
            with self.assertRaises(ValueError):get_cache(p,self.a,self.bank,{'Train':self.q[::-1]})
    def test_heads_offset_and_receptive_fields(self):
        self.assertGreaterEqual(1+2*sum(DILATIONS),720)
        self.assertGreaterEqual(1+2*sum(DECODE),96)
        model=Model().eval()
        x,v=normalized_batch(self.a,self.q,self.bank.ps,self.bank.ws,'B2',self.bank,self.cache,'Train',np.arange(3),'cpu')
        y=model(*x,arm='B2',scales=v)
        self.assertEqual(y.shape,(3,96,3))
        for c in range(3):
            g=torch.autograd.grad(y[:,:,c].square().mean(),model.heads[c].weight,retain_graph=True)[0]
            self.assertGreater(float(g.abs().sum()),0)
        p,w,u,c=x
        diff=model(p+5,w,u,c,arm='B2',scales=v)-y
        torch.testing.assert_close(diff,torch.full_like(y,5),atol=3e-6,rtol=0)
        with self.assertRaises(ValueError):model(*x,arm='B0',scales=v)
        self.assertEqual(model(*x,arm='B0').shape,(3,96,3))
        expected=sum(layer(t.transpose(-1,-2)).transpose(-1,-2) for layer,t in zip(model.retrieval.projections,v))
        torch.testing.assert_close(model.retrieval(v),expected)
    def test_checkpoints_rng_and_inversion(self):
        c,_=configuration()
        torch.manual_seed(3)
        model=Model()
        opt=torch.optim.AdamW(model.parameters())
        identity={'torch':str(torch.__version__),'target':'synthetic'}
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'LAST.pt'
            rng=torch.get_rng_state()
            atomic_save(p,dict(epoch=2,identity=identity,model=model.state_dict(),
                optimizer=opt.state_dict(),rng=rng,cuda_rng=None))
            expected=torch.rand(2)
            loaded=resume_state(p,model,opt,identity,'cpu')
            self.assertEqual(loaded['epoch'],2)
            torch.testing.assert_close(torch.rand(2),expected)
        self.assertTrue(slot_better({'C':{'key':[2,1,1]}},'C',(2,1,0)))
        self.assertFalse(slot_better({'O':{'key':[1]}},'O',(1,)))
        q=np.array([self.a.train_rows-L])
        pos=np.arange(1)
        pred=predict(model,'B0',self.a,q,(self.bank.ps,self.bank.ws),None,None,'Ordinary Val','cpu')
        x,_=normalized_batch(self.a,q,self.bank.ps,self.bank.ws,'B0',None,None,'Ordinary Val',pos,'cpu')
        expected=model(*x,arm='B0').detach().numpy()*self.bank.ps[1]+self.bank.ps[0]
        np.testing.assert_allclose(pred,expected)
    def test_training_stays_no_go(self):
        with self.assertRaisesRegex(PermissionError,'PREPARATION_ONLY'):verify_launch(None)
        with self.assertRaises(PermissionError):verify_launch('other')
        cfg,matrix=configuration()
        self.assertEqual(len(matrix),9)


    def test_end_to_end_fit_resume_on_synthetic(self):
        import json
        from unittest.mock import patch
        import runner
        data=self.a
        c,matrix=configuration()
        c={**c,'width':2,'epochs':2,'batch':2}
        split={'Train':self.q[:2],'Ordinary Val':np.array([data.train_rows-L]),
               'Cold-Val':np.array([data.train_rows+96-L])}
        isolate={str(data.times[ids[0]+L])[:10]:dict(cold_label='NONCOLD',gb_valid='False')
                 for dom,ids in split.items() if dom!='Train'}
        strong={k:np.ones(3)*1e3 for k in ('mae','rmse','ramp_mae','r2')}
        strong.update(pv_day_mae=1e3,pv_day_rmse=1e3,pv_day_ramp_mae=1e3)
        def args(path):
            return (path,matrix[0],c,data,split,(self.bank.ps,self.bank.ws),None,None,None,'cpu')
        save=runner.atomic_save
        def stop(p,state):
            save(p,state)
            if p.name=='LAST.pt' and state['epoch']==1:raise InterruptedError('synthetic stop')
        with tempfile.TemporaryDirectory() as tmp,patch.object(runner,'label_strata',return_value=isolate),patch.object(runner,'ordinary_reference',return_value=strong):
            full=Path(tmp)/'full'
            resumed=Path(tmp)/'resumed'
            base=runner.run_fit(*args(full))
            with patch.object(runner,'atomic_save',side_effect=stop):
                with self.assertRaises(InterruptedError):
                    runner.run_fit(*args(resumed))
            result=runner.run_fit(*args(resumed))
            self.assertEqual(base,result)
            for slot in ('O','C'):
                p=torch.load(full/f'{slot}.pt',weights_only=True)['weights']
                q=torch.load(resumed/f'{slot}.pt',weights_only=True)['weights']
                for k in p:torch.testing.assert_close(p[k],q[k],rtol=0,atol=0)
            self.assertEqual(runner.run_fit(*args(resumed)),result)

if __name__=='__main__':unittest.main(verbosity=2)

