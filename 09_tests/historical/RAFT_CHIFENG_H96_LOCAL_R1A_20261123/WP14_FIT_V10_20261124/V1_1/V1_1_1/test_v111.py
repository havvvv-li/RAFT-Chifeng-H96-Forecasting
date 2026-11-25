import tempfile
from pathlib import Path
from unittest import TestCase,main
from unittest.mock import patch
import numpy as np
import torch
from core import Development,GRID,L,H,calendar,N,ORDINARY_END,ARMS
import runner as r
from candidate_pv import transform
from multiscale import train_scale

class Acceptance(TestCase):
    def test_mse_not_max_rmse(self):
        z=np.zeros((2,H,3))
        a=z+np.array([1.4,0,0])
        b=z+np.array([1,1,1])
        self.assertGreater(np.max(np.sqrt((a*a).mean((0,1)))),1.)
        self.assertLess(r.normalized_mse(z,a,np.ones(3)),r.normalized_mse(z,b,np.ones(3)))
        self.assertAlmostEqual(r.normalized_mse(z,a,np.ones(3)),1.4**2/3)
    def test_mse_not_mae_or_ramp(self):
        z=np.zeros((3,H,3))
        a=z.copy()
        a[:,48,:]=12
        b=np.broadcast_to(((-1.)**np.arange(H))[None,:,None],z.shape)
        # B has lower MSE; A has lower MAE and lower Ramp MAE with identical lag denominators.
        self.assertLess(r.normalized_mse(z,b,np.ones(3)),r.normalized_mse(z,a,np.ones(3)))
        for reduce in (lambda x:np.abs(x).mean(),lambda x:np.abs(np.diff(x,axis=1)).mean()):
            self.assertLess(reduce(a),reduce(b))
    def test_equal_targets_and_validation(self):
        z=np.zeros((4,H,3))
        sd=np.array([1.,100.,1000.])
        for c in range(3):
            a=z.copy();a[:,:,c]=sd[c]
            self.assertAlmostEqual(r.normalized_mse(z,a,sd),1/3)
        a=z.copy();a[-1,-1,-1]=1000
        self.assertAlmostEqual(r.normalized_mse(z,a,sd),1/z.size)
        for bad in (a[:1],a[:,:95],a[:,:,:2],a+np.nan):
            with self.assertRaises(ValueError):r.normalized_mse(z,bad,sd)
        with self.assertRaises(ValueError):r.normalized_mse(z,a,[1,0,1])
    def test_independent_min_mse_and_ties(self):
        slots={}
        for epoch,(o,c) in enumerate([(1.3,.2),(.4,.8),(.4,.2)],1):
            for key,value in [('O',o),('C',c)]:
                if r.slot_better(slots,key,value):slots[key]=dict(epoch=epoch,normalized_mse=value)
        self.assertEqual((slots['O']['epoch'],slots['C']['epoch']),(2,1))
    def test_c_route_mean_and_rule(self):
        data=[dict(arm=a,seed=s,ordinary_eligible=True,cold_normalized_mse=v)
              for a,vs in zip(ARMS,[(1,2,3),(2,2,2),(1,1,1)]) for s,v in enumerate(vs)]
        self.assertEqual(r.select_c(data),'B2')
        data[-1]['ordinary_eligible']=False
        self.assertEqual(r.select_c(data),'B0')
        for d in data:d['ordinary_eligible']=False
        self.assertEqual(r.select_c(data),'NO-GO')
        with self.assertRaises(ValueError):r.select_c(data[:-1])
    def test_pv_masks_and_twilight(self):
        x=np.array([[1,8,2],[2,7,4],[5,6,8],[1,-2,3],[4,-3,5]],dtype=float)
        y,n=transform(x,np.array([-7,-6,-5.99,0.0,2.]))
        np.testing.assert_array_equal(n,[True,True,False,False,False])
        np.testing.assert_array_equal(y[:,1],[0,0,6,0,0])
        np.testing.assert_array_equal(y[:,[0,2]],x[:,[0,2]])
    def test_ordinary_105_gate(self):
        dates=GRID[N:ORDINARY_END:96].astype('datetime64[D]').astype(str).tolist()
        ref={k:np.ones(3) for k in ('mae','rmse','ramp_mae')}
        ref.update(pv_day_mae=1,pv_day_rmse=1,pv_day_ramp_mae=1)
        x={k:v*1.049 for k,v in ref.items()}
        gate=lambda a,ver=r.TARGET,axis=dates:r.ordinary_pass(a,ref,candidate_target=r.TARGET,
                  baseline_target=ver,candidate_dates=dates,baseline_dates=axis)
        self.assertTrue(gate(x))
        self.assertTrue(gate({**x,'pv_day_ramp_mae':1.05}))
        for key,value in [('pv_day_ramp_mae',1.051),('pv_day_ramp_mae',np.nan),('mae',[1,1,1.051])]:
            self.assertFalse(gate({**x,key:value}))
        self.assertFalse(gate({k:v for k,v in x.items() if k!='pv_day_ramp_mae'}))
        self.assertFalse(gate(x,axis=dates[:-1]))
        self.assertFalse(gate(x,ver='Phys-v1.1-PVday0'))
    def test_resume_duplicate_and_four_cross_evaluations(self):
        torch.set_num_threads(2)
        rng=np.random.default_rng(4)
        n=1320
        p=rng.normal(size=(1700,3))
        w=rng.normal(size=(1700,8))
        data=Development(p,w,calendar(len(p)),GRID[:len(p)],n)
        c,m=r.configuration()
        c={**c,'width':2,'epochs':2,'batch':2}
        idx={'Train':np.array([20,27]),'Ordinary Val':np.array([n-L]),'Cold-Val':np.array([n+H-L])}
        sc=(train_scale(p[:n]),train_scale(w[:n]))
        labels={str(data.times[j[0]+L])[:10]:dict(cold_label='NONCOLD',gb_valid='False')
                for g,j in idx.items() if g!='Train'}
        reference={k:[1.,1.,1.] for k in ('mae','rmse','ramp_mae')}
        reference.update(pv_day_mae=1.,pv_day_rmse=1.,pv_day_ramp_mae=1.)
        with tempfile.TemporaryDirectory() as d,patch.object(r,'label_strata',return_value=labels), \
            patch.object(r,'ordinary_reference',return_value=reference):
            base=Path(d)/'base'
            continued=Path(d)/'continued'
            def args(p):return (p,m[0],c,data,idx,sc,None,None,None,'cpu')
            expected=r.run_fit(*args(base))
            save=r.atomic_save
            def stop(p,state):
                save(p,state)
                if p.name=='LAST.pt' and state['epoch']==1:raise InterruptedError('synthetic')
            with patch.object(r,'atomic_save',side_effect=stop):
                with self.assertRaises(InterruptedError):r.run_fit(*args(continued))
            got=r.run_fit(*args(continued))
            self.assertEqual(got,expected)
            with patch.object(r,'ready_model',side_effect=AssertionError('Duplicate restarted')):
                self.assertEqual(r.run_fit(*args(continued)),expected)
            cross=r.read(continued/'CHECKPOINT_CROSS_EVALUATION.json')
            self.assertEqual({(i['slot'],i['domain']) for i in cross},{(s,k) for s in ('O','C') for k in idx if k!='Train'})
            for s in ('O','C'):
                a,b=[torch.load(path/f'{s}.pt',weights_only=True) for path in (base,continued)]
                self.assertEqual(a['epoch'],b['epoch'])
                self.assertEqual(a['normalized_mse'],b['normalized_mse'])
                for k in a['weights']:torch.testing.assert_close(a['weights'][k],b['weights'][k],atol=0,rtol=0)
    def test_launch_stops_before_data_and_outputs(self):
        with self.assertRaisesRegex(PermissionError,'solar provenance'):r.verify_launch(r.SCOPE)
        with self.assertRaisesRegex(PermissionError,'solar provenance'):r.development('formal-development')
        with self.assertRaises(PermissionError):r.development('Final Test')
        with self.assertRaises(PermissionError):r.development('formal-development',audit_parent=True)
if __name__=='__main__':main(verbosity=2)

