import csv
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
import torch
import torch.nn.functional as F
from wp11_runner import *
from src.raft import RAFT, overlap

ROOT11=Path(__file__).resolve().parent
torch.set_num_threads(2)

class PinnedDataset(StrideWindows):
    pred_len=96
    def __getitem__(self,i):
        slot,x,y=super().__getitem__(i)
        return slot,x.numpy(),y.numpy(),None,None

class WP11(unittest.TestCase):
    def test_windows_and_count(self):
        data=torch.arange(N).reshape(-1,1)
        for l,count in ((96,25057),(192,24961),(336,24817),(720,24433)):
            ds=StrideWindows(data,l)
            self.assertEqual(len(ds),count)
            for i in range(count):
                k,x,y=ds[i]
                self.assertEqual((k,len(x),len(y),int(x[0]),int(x[-1]),int(y[0]),int(y[-1])),
                                 (i,l,H,i,i+l-1,i+l,i+l+H-1))

    def test_shuffle_coverage_and_tail(self):
        dl=training_loader(StrideWindows(torch.zeros(N,1)),0)
        batches=[ids for ids,_,_ in dl]
        allids=torch.cat(batches)
        self.assertEqual((len(batches),len(batches[-1])),(764,17))
        torch.testing.assert_close(allids.sort().values,torch.arange(SIZE))
        self.assertFalse(torch.equal(allids,torch.arange(SIZE)))

    def test_full_mask_artifact(self):
        with (ROOT11/'MASK_PARITY_ALL_QUERIES.csv').open(encoding='utf-8-sig') as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),SIZE)
        for i,r in enumerate(rows):
            self.assertEqual(int(r['raw_start_index']),i)
            self.assertEqual(r['exact_parity'],'True')
            self.assertGreaterEqual(int(r['eligible']),20)

    def test_mask_boundaries_and_frozen_runner(self):
        q=torch.tensor([0,1,814,815,816,12000,SIZE-817,SIZE-816,SIZE-1])
        c=torch.arange(SIZE)
        m=official_mask(q,SIZE)
        self.assertTrue(torch.equal(m,interval_mask(q,c)))
        self.assertTrue(torch.equal(m,overlap(q,c,L)))
        self.assertTrue(torch.all(m[torch.arange(len(q)),q]))
        self.assertTrue(torch.all((~m).sum(1)>=20))

    def test_development_and_sealed_scope(self):
        self.assertEqual(len(evaluation_index('Ordinary Val')),68)
        self.assertEqual(len(evaluation_index('Cold-Val')),3)
        for domain in ('Final Test','Test','December'):
            with self.assertRaises(PermissionError):evaluation_index(domain)

    def test_matrix_and_gate(self):
        matrix=candidates()
        self.assertEqual(len({r[0] for r in matrix}),36)
        for extra in ([],['--grant','not-valid']):
            r=subprocess.run([sys.executable,str(ROOT11/'wp11_runner.py'),*extra],capture_output=True,text=True)
            self.assertNotEqual(r.returncode,0)
            self.assertIn('PREPARATION_ONLY',r.stderr)

    def test_pinned_retrieval_parity_and_backward(self):
        def trace(fn):
            indices=[]; scores=[]; weights=[]
            topk=torch.topk; softmax=F.softmax
            def tk(x,*args,**kwargs):
                out=topk(x,*args,**kwargs);indices.append(out.indices.clone());scores.append(out.values.clone());return out
            def sm(x,*args,**kwargs):
                out=softmax(x,*args,**kwargs);weights.append(out.clone());return out
            with patch('torch.topk',tk), patch.object(F,'softmax',sm):
                y=fn()
            return y,indices[0],scores[0],weights[0]
        evidence=[]
        for c in (1,3):
            data=torch.randn(3500,c,generator=torch.Generator().manual_seed(14))
            ds=PinnedDataset(data)
            cls=pinned_class()
            ref=cls(seq_len=L,pred_len=H,channels=c,n_period=3,topm=20)
            ref.prepare_dataset(ds)
            ad=exact_bank(data)
            torch.testing.assert_close(ref.train_data_all_mg,ad.train_data_all_mg,rtol=0,atol=0)
            torch.testing.assert_close(ref.y_data_all_mg,ad.y_data_all_mg,rtol=0,atol=0)
            ids=torch.tensor([0,815,1200,len(ds)-1])
            x=torch.stack([data[i:i+L] for i in ids.tolist()])
            for training in (True,False):
                expected=trace(lambda:ref.retrieve(x,ids,train=training))
                got=trace(lambda:ad.retrieve(x,ids,train=training))
                for a,b in zip(got,expected):torch.testing.assert_close(a,b,rtol=0,atol=0)
                evidence.append((c,training,len(ds),True,0,0,0))
            model=RAFT(L,c,20)
            initial={k:t.clone() for k,t in model.state_dict().items()}
            output=model(x,tuple(got[0][i,:,::g] for i,g in enumerate(ad.period_num)))
            y=torch.stack([data[i+L:i+L+H] for i in ids.tolist()])
            self.assertEqual(tuple(output.shape),(4,96,c))
            grads=torch.autograd.grad((output-y).square().mean(),tuple(model.parameters()))
            self.assertTrue(all(t.isfinite().all().item() for t in grads))
            for name,t in model.state_dict().items():torch.testing.assert_close(t,initial[name],rtol=0,atol=0)
        with (ROOT11/'RETRIEVAL_PARITY_NUMERICS.csv').open('w',encoding='utf-8',newline='') as f:
            w=csv.writer(f);w.writerow(['channels','train_mask','candidates','topm_order_exact','topm_score_maxdiff','softmax_maxdiff','value_maxdiff']);w.writerows(evidence)

if __name__=='__main__':
    unittest.main(verbosity=2)

