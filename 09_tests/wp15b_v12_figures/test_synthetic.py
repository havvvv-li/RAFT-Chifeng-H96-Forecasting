"""Exercise the independent plotter with explicit synthetic receipt fixtures only."""
from pathlib import Path
import json
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'07_src/wp15b_v12_figures'))
import render as f

def dump(p,x):p.write_text(json.dumps(x),encoding='utf8')

def fixture(root):
    x=np.arange(7*96).reshape(7,96)
    daylight=(x%96>=26)&(x%96<=70)
    night=(x%96<22)|(x%96>75)
    truth=np.stack((35+10*np.sin(x*.1),daylight*(30+20*np.cos(x*.04)),80+5*np.sin(x*.15)),axis=-1)
    for arm in f.ARMS:
        for seed in f.SEEDS:
            fid=f.fit_id(arm,seed)
            folder=root/fid;folder.mkdir(parents=True)
            identity=dict(row=dict(fit_id=fid,arm=arm,seed=str(seed)),scope=f.SCOPE,release=f.RELEASE)
            if arm!='E0':identity['e0_receipt']=f.sha(root/f.fit_id('E0',seed)/'COMPLETE.json')
            arrays={}; metrics=[]
            for slot in f.SLOTS:
                raw=truth+np.sin(x[...,None]/16+seed+int(arm[1]))*(1 if slot=='C' else 2)
                nonneg=raw.copy();nonneg[:,:,1]=np.maximum(0,raw[:,:,1])
                projected=nonneg.copy();projected[:,:,1][night]=0
                for domain,s in f.DOMS.items():
                    prefix=f'{slot}/{domain}/'
                    for k,v in dict(dates=f.DAYS,day=daylight,night=night,truth=truth,normalized_raw=raw/10,raw=raw,
                                    nonnegative=nonneg,night_projected=projected).items():arrays[prefix+k]=v[s]
                    arrays[prefix+'train_sd']=np.ones(3)*10
                    for t in f.TARGETS:
                        for p in f.PROJECTIONS:
                            for d in ['ALL',*f.DAYS[s]]:
                                for sg in (('all','day','transition','night_transition_pairs') if t=='PV' else ('all',)):
                                    m=dict(slot=slot,domain=domain,projection=p,date=d,target=t,segment=sg)
                                    value=.6+int(arm[1])*.015+(seed%2)*.01
                                    m.update({k:None if k=='r2' and d!='ALL' else value for k in f.METRICS})
                                    metrics.append(m)
            epochs=[]
            for e in range(1,21):
                row=dict(epoch=e,loss=1/e,point=.7/e,lr=.0003/e,V_normalized_mse=.01*(e-18)**2+.1,
                         C_normalized_mse=.01*(e-15)**2+.2)
                if arm=='E1':
                    for t in f.TARGETS:
                        row.update({f'{t}_level_std':e/9,f'{t}_dynamic_std':e/10})
                epochs.append(row)
            np.savez_compressed(folder/f.NAMES[0],**arrays)
            dump(folder/f.NAMES[1],metrics);dump(folder/f.NAMES[2],epochs)
            dump(folder/'COMPLETE.json',dict(identity=identity,outputs={n:f.sha(folder/n) for n in f.NAMES},
                                           selection=dict(v_epoch=18,c_epoch=15)))

class TestFigures(unittest.TestCase):
    def test_complete_contract_and_render(self):
        rows=f.planned()
        self.assertEqual(len(rows),198)
        self.assertEqual(sum(r['figure_type']=='forecast_dynamics' for r in rows),180)
        self.assertEqual(len({r['figure_id'] for r in rows}),198)
        self.assertEqual(set(d for r in rows for d in r['domain'].split(';')),{'Val','Cold-Val','Val-Aux'})
        self.assertEqual(set(x for r in rows for x in r['date_range'].split('..')),{'2022-12-13','2022-12-17','2022-12-18','2022-12-19'})
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);run=p/'fixture';fixture(run)
            def choose(r):
                text=r['figure_id']
                return ((text.startswith(f.fit_id('E1',42)) and
                        ('__C__Cold-Val__all__raw__' in text or r['figure_type']=='E1_level_dynamic_logs'))
                       or r['figure_id'].startswith('E4-vs-E0'))
            out=p/'out';ret=f.run(run,out,synthetic=True,choose=choose)
            selected=[r for r in ret if r['status']=='SYNTHETIC_ONLY']
            self.assertEqual(len(selected),3)
            for row in selected:
                self.assertTrue((out/row['output_paths']).read_bytes().startswith(b'%PDF-'))
            self.assertEqual(f.read(out/'FIGURE_RECEIPT.json')['fit_count'],10)
            self.assertEqual(f.read(out/'FIGURE_RECEIPT.json')['final_test_access'],0)
            self.assertTrue(f.configure_font())
            sample=next(x for x in selected if x['figure_type']=='forecast_dynamics')
            evidence=ROOT/'12_figures/wp15b_v12'
            evidence.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(out/sample['output_paths'],evidence/'SYNTHETIC_E1_S42_C_COLD_RAW.pdf')
            dump(evidence/'SYNTHETIC_RECEIPT.json',dict(**f.read(out/'FIGURE_RECEIPT.json'),
                 validated_manifest_rows=len(rows),rendered_types=[r['figure_type'] for r in selected],
                 synthetic_pdf_sha256=f.sha(evidence/'SYNTHETIC_E1_S42_C_COLD_RAW.pdf'),font_fallback=f.configure_font()))

    def test_bad_npz_and_cross_reference(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);fixture(p)
            target=p/f.fit_id('E0',42)
            a=f.load_fit(p,'E0',42)[0]
            b={**a,'C/Val/truth':a['C/Val/truth']+1}
            with self.assertRaisesRegex(ValueError,'Same-seed'):
                f.check_pair(a,b)
            z=target/f.NAMES[0]
            rec=f.read(target/'COMPLETE.json')
            def corrupt(arrays,pattern):
                np.savez(z,**arrays);rec['outputs'][z.name]=f.sha(z);dump(target/'COMPLETE.json',rec)
                with self.assertRaisesRegex(ValueError,pattern):f.load_fit(p,'E0',42)
            corrupt({**a,'C/Val/dates':np.array(['2022-12-20']*7)},'dates differ')
            corrupt({**a,'C/Val/raw':np.ones((7,95,3))},'Invalid raw array')
            corrupt({**a,'C/Val/raw':np.full((7,96,3),np.nan)},'nonfinite')
            corrupt({**a,'C/Final-Test/truth':np.zeros((1,96,3))},'exactly approved')
            (target/'COMPLETE.json').unlink()
            ret=f.run(p,p/'pending',synthetic=True,choose=lambda r:False)
            self.assertFalse(any(r['status']=='SYNTHETIC_ONLY' for r in ret))

if __name__=='__main__':unittest.main(verbosity=2)

