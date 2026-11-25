import csv
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,main
from unittest.mock import patch
import numpy as np
import torch
from run_first12 import *

class Runner(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks, cls.env=preflight()

    def test_identity_scope(self):
        self.assertEqual(len(self.tasks),12)
        reg=rows(PREP/'WP11_CANDIDATE_TASK_REGISTRY.csv')
        for candidate in reg:
            if candidate['lr']!='0.0001':
                changed=[dict(x) for x in self.tasks]
                changed[-1]['fit_id']=candidate['fit_id']
                with self.assertRaises(PermissionError):whitelist(changed,reg)
        with self.assertRaises(PermissionError):evaluation_index('Final Test')

    def test_prefix_only(self):
        data=np.ones((334*96,17))
        data[N:]=np.nan
        t=np.datetime64('2022-01-01','m')+np.arange(334*96)*np.timedelta64(15,'m')
        f=BytesIO();np.savez_compressed(f,values=data,time=t)
        got=train_prefix(f.getvalue())
        self.assertEqual(got.shape,(N,3))
        self.assertTrue(np.isfinite(got).all())

    def test_shuffle_retrieval_index_and_updates(self):
        a=torch.arange(N,dtype=torch.float32).reshape(-1,1)
        ds=StrideWindows(a)
        loaded=training_loader(ds,0)
        ch=[(ix,x[:,0,0]) for ix,x,y in loaded]
        self.assertEqual(len(ch),STEPS);self.assertEqual(len(ch[-1][0]),17)
        for ix,x0 in ch:torch.testing.assert_close(ix,x0.to(torch.long))
        flat=torch.cat([v[0] for v in ch])
        for e in range(1,11):check_epoch(flat,e*STEPS,e)
        self.assertEqual(EPOCHS*STEPS,TOTAL)
        with self.assertRaises(ValueError):check_epoch(flat,7639,10)

    def test_cache_index_reuse(self):
        ds=StrideWindows(torch.arange(900,dtype=torch.float32).reshape(-1,1))
        calls=[]
        class Oracle:
            period_num=(4,2,1)
            def retrieve(self,x,ix,train):
                calls.append(len(x));torch.testing.assert_close(x[:,0,0].cpu(),ix.float())
                return ix.to('cuda').float()[None,:,None,None].expand(3,-1,96,1)
        built=train_cache(ds,Oracle())
        initial=len(calls)
        choice=torch.tensor([84,0,44,17])
        for _ in range(10):
            for a in pick(built,choice):
                torch.testing.assert_close(a[:,0,0].cpu(),choice.float())
        self.assertEqual(len(calls),initial)
        self.assertEqual(sum(calls),len(ds))

    def test_synthetic_all_modes_checkpoints_cross_and_resume(self):
        for mode in MODES:
            with self.subTest(mode=mode),TemporaryDirectory() as tmp:
                d=Path(tmp)
                spec=Fit(mode,720,20,0);m=seed_model(mode,0)
                c=m.channels
                t=torch.randn(1000,c)
                bank=exact_bank(t)
                dev={}
                for domain,n in (('Ordinary Val',68),('Cold-Val',3)):
                    x=torch.randn(n,720,c);y=torch.randn(n,96,c)
                    dev[domain]=(x,y,[(i*96,(i+1)*96) for i in range(n)],valid_cache(x,bank))
                x=torch.randn(3,720,c);y=torch.randn(3,96,c)
                z=valid_cache(x,bank)
                pred=m(x.cuda(),pick(z,slice(None)))
                grad=torch.autograd.grad((pred-y.cuda()).square().mean(),tuple(m.parameters()))
                self.assertGreater(grad_norm(grad),0)
                opt=torch.optim.Adam(m.parameters(),lr=LR)
                ck=Checkpoints(d/'checkpoint',spec,{'synthetic':True})
                sc=Scaler(np.zeros(c),np.ones(c))
                ck._save('O',2,m,opt,{'O':1.,'C':2.},sc)
                ck._save('C',5,m,opt,{'O':2.,'C':1.},sc)
                ck._save('final',10,m,opt,{'O':2.,'C':2.},sc)
                labels={dom:{'ECF-B2':[None]*n,'GB/T 20484–2017':[False]*n} for dom,n in [('ordinary',68),('cold',3)]}
                finish_report(d,spec,ck,m,sc,dev,labels,np.zeros(68*96,dtype=bool))
                self.assertEqual({r['epoch'] for r in rows(d/'CHECKPOINT_METRICS.csv')},{'2','5','10'})
                ids={'fit_id':'synthetic'}
                dig={p.relative_to(d).as_posix():file_digest(p) for p in d.rglob('*') if p.is_file()}
                emit(d/'epoch_log.csv',[{'epoch':10}]);emit(d/'step_log.csv',[{'step':1}])
                emit(d/'CHECKPOINT_SHA256.csv',[{'slot':'O'}])
                for p in ('epoch_log.csv','step_log.csv','CHECKPOINT_SHA256.csv'):dig[p]=file_digest(d/p)
                result=dict(status='complete',fit_id='synthetic',binding={'synthetic':True},
                            summary={'updates':7640,'epochs':10},outputs_sha256=dig)
                write_record(d/'FIT_RECEIPT.json',result)
                self.assertEqual(verify_completed(d,ids,{'synthetic':True})['updates'],7640)
                result['status']='reserved';write_record(d/'FIT_RECEIPT.json',result)
                with self.assertRaises(RuntimeError):verify_completed(d,ids,{'synthetic':True})
                del bank
                gc.collect();torch.cuda.empty_cache()

if __name__=='__main__':main(verbosity=2)

