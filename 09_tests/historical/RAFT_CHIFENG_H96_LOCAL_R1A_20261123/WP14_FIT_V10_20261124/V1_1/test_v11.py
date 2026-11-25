import unittest
from pathlib import Path
import tempfile
from unittest.mock import patch
import csv
import numpy as np
import torch
from core import Model,H,PERIODS,HERE,GRID,N,ORDINARY_END
from runner import ordinary_pass,TARGET,atomic_save,resume_state,isolate_checkpoint_staging
import cache
from test_fit import Checks,fake
from multiscale import MultiScale
from retrieval import Bank,Query,ranking
from assets import csv_out

class V11(unittest.TestCase):
    def test_scale(self):
        torch.set_num_threads(2)
        torch.manual_seed(10)
        m=Model().eval()
        raw=[torch.randn(2,3,96//g,3) for g in PERIODS]
        proj=[a(v.transpose(-1,-2)).transpose(-1,-2) for a,v in zip(m.retrieval.projections,raw)]
        actual=m.retrieval(raw)
        expected=torch.stack(proj).sum(0)
        torch.testing.assert_close(actual,expected,atol=0,rtol=0)
        assert actual.shape==(2,3,96,3)
        results=[]
        for j,t in enumerate(('Wind','PV','Load')):
            grad=torch.autograd.grad(actual[:,j].square().mean(),m.retrieval.scale_logits,retain_graph=True)[0]
            assert torch.isfinite(grad).all() and grad[j].abs().sum()>0
            assert grad[[k for k in range(3) if k!=j]].count_nonzero()==0
            results.append(dict(target=t,periods='P4/P2/P1',shape=str(tuple(actual.shape)),
                initial_alpha='1/1/1',weight_sum=3,max_error=float((actual-expected).abs().max().detach()),
                grad=grad[j].tolist(),off_target_grad=0,status='PASS'))
        with torch.no_grad():m.retrieval.scale_logits[1,0]=.7
        a=m.retrieval.scale_weights()
        torch.testing.assert_close(a.sum(1),torch.full((3,),3.))
        for j in range(3):
            manual=sum(a[j,i]*p[:,j] for i,p in enumerate(proj))
            torch.testing.assert_close(m.retrieval(raw)[:,j],manual)
        b1=Model()
        b2=Model()
        assert b1.retrieval.scale_logits.data_ptr()!=b2.retrieval.scale_logits.data_ptr()
        csv_out(HERE/'SCALE_WEIGHT_TESTS.csv',results)
    def test_ordinary_gate(self):
        dates=GRID[N:ORDINARY_END:96].astype('datetime64[D]').astype(str).tolist()
        base={k:[1.]*3 for k in ('mae','rmse','ramp_mae')}
        base.update(pv_day_mae=1.,pv_day_rmse=1.,pv_day_ramp_mae=1.)
        out=[]
        for name,want in [('1.049',True),('1.05',True),('wind-rmse',False),('pv-ramp',False),
            ('load-mae',False),('missing',False),('NaN',False),('date',False),('both-truncated',False),
            ('version',False),('zero-equal',True),('zero-increase',False)]:
            b={**base}
            a={k:np.asarray(v)*1.049 for k,v in b.items()}
            cd,bd=dates,dates
            bt=TARGET
            if name=='1.05':a['pv_day_ramp_mae']=1.05
            if name=='wind-rmse':a['rmse'][0]=1.051
            if name=='load-mae':a['mae'][2]=1.051
            if name=='pv-ramp':a['pv_day_ramp_mae']=1.051
            if name=='missing': del a['pv_day_ramp_mae']
            if name=='NaN':a['pv_day_ramp_mae']=np.nan
            if name=='date':bd=dates[:-1]
            if name=='both-truncated':bd=cd=dates[:-1]
            if name=='version':bt='Phys-v1'
            if name.startswith('zero-'):
                b['pv_day_ramp_mae']=0
                a['pv_day_ramp_mae']=0 if name=='zero-equal' else .001
            got=ordinary_pass(a,b,candidate_target=TARGET,baseline_target=bt,
                            candidate_dates=cd,baseline_dates=bd)
            assert got==want,name
            out.append(dict(case=name,accepted=got,expected=want,status='PASS'))
        csv_out(HERE/'ORDINARY_NONINFERIORITY_TESTS.csv',out)
    def test_faults_and_lock(self):
        torch.set_num_threads(2)
        d=fake(1800,2000)
        bank=MultiScale(d,'cpu')
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            p=root/'cache'
            q={'Train':np.array([1])}
            with patch.object(cache,'build',side_effect=InterruptedError('injected')):
                with self.assertRaises(InterruptedError):cache.get_cache(p,d,bank,q)
            assert not p.exists() and list(root.glob('cache.stage.*.quarantine.*'))
            orphan=root/'cache.stage.orphan';orphan.mkdir()
            cache.get_cache(p,d,bank,q)
            assert not orphan.exists()
            with patch.object(cache.msvcrt,'locking',side_effect=OSError('already locked')):
                with self.assertRaises(OSError):cache.get_cache(p,d,bank,q)
            f=p/'arrays.npz';f.write_bytes(b'corrupted')
            with self.assertRaisesRegex(ValueError,'quarantined'):cache.get_cache(p,d,bank,q)
            assert not p.exists() and list(root.glob('cache.quarantine.*'))
            cache.get_cache(p,d,bank,q)
    def test_dependency_and_checkpoint_tamper(self):
        with tempfile.TemporaryDirectory() as temp:
            d=Path(temp);p=d/'LAST.pt'
            f=d/'LAST.pt.stage.dead';f.write_bytes(b'partial')
            isolate_checkpoint_staging(d)
            assert not f.exists() and (d/'LAST.pt.stage.dead.quarantine').exists()
            atomic_save(p,{'identity':{'valid':1}})
            with self.assertRaisesRegex(ValueError,'Resume identity'):resume_state(p,None,None,{},'cpu')
            with self.assertRaises(PermissionError):
                from core import development
                development('Final Test')
            with self.assertRaises(PermissionError):
                from runner import verify_launch
                verify_launch(None)
    def test_original_d4_p1(self):
        data=fake(1800,2000)
        a=Bank(data.power[:1800],data.weather[:1800],None,device='cpu')
        b=MultiScale(data,'cpu')
        s=1800-720
        p=data.power[s:s+720]
        u=data.weather[s+720:s+816]
        q=Query(s,p,None,u,None)
        direct=b.retrieve(p[None],u[None],np.array([s]),train=False)[2][1]
        for j in (0,1):
            orig=ranking(a,q,'D4',j)
            np.testing.assert_array_equal(direct[0][0,j],orig.key_ids)
            np.testing.assert_allclose(direct[1][0,j],orig.weights(20),rtol=1e-6)
if __name__=='__main__':unittest.main(verbosity=2)

