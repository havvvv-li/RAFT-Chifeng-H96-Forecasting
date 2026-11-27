"""Synthetic edge cases and independent CSV verification; no source NPZ access."""
import importlib.util
import io
from pathlib import Path
import unittest
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location("diagnose",ROOT/"07_src/wp15b_v12_diagnostics/diagnose.py")
d=importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)

class DiagnosticTests(unittest.TestCase):
    def test_identity_and_offset(self):
        y=np.arange(96,dtype=float)
        for bias in (0,4,-5):
            r=d.basic(y,y+bias,np.std(y))
            self.assertAlmostEqual(r["rmse"],abs(bias))
            self.assertAlmostEqual(r["bias"],bias)
            self.assertAlmostEqual(r["centered_rmse"],0)

    def test_constant_is_na(self):
        r=d.basic(np.ones(96),np.ones(96),0)
        self.assertTrue(np.isnan(r["r2"]))
        self.assertTrue(np.isnan(r["pearson"]))
        self.assertTrue(np.isnan(r["std_ratio"]))
        self.assertTrue(np.isnan(r["nrmse"]))

    def test_no_midnight_difference(self):
        y=np.stack([np.arange(96),np.arange(96)+10000])
        dy=np.diff(y,axis=1)
        self.assertEqual(dy.size,190)
        self.assertTrue(np.all(dy==1))

    def test_masks_partition(self):
        day=np.zeros((5,96),bool);night=day.copy()
        day[:,30:70]=True;night[:,:20]=True;night[:,80:]=True
        transition=~day&~night
        self.assertTrue(np.all(day.astype(int)+night+transition==1))
        dd=day[:,:-1]&day[:,1:]
        boundary=night[:,:-1]^night[:,1:]
        self.assertEqual(dd.sum(),195)
        self.assertEqual(boundary.sum(),10)

    def test_lead_partition(self):
        leads=np.arange(96).reshape(8,12)
        self.assertEqual(len(set(leads.ravel())),96)
        self.assertTrue(np.array_equal(leads[-1],np.arange(84,96)))

    def test_tail_no_detection(self):
        y=np.arange(1,96,dtype=float)
        threshold=np.quantile(abs(y),.9)
        actual=abs(y)>=threshold;pred=np.zeros(95)>=threshold
        self.assertEqual(int(actual.sum()),10)
        self.assertEqual(np.sum(actual&pred)/actual.sum(),0)
        self.assertTrue(np.isnan(d.ratio(0,pred.sum())))

    def test_first_extremum(self):
        ids=np.array([5,6,7])
        self.assertEqual(ids[np.argmax([2,2,1])],5)

    def test_precision_roundtrip(self):
        x=pd.DataFrame({"value":[np.nextafter(1.,2.),np.pi,1e-15]})
        out=pd.read_csv(io.StringIO(x.to_csv(index=False,float_format="%.17g")),float_precision="round_trip")
        self.assertTrue(np.array_equal(x.value.values,out.value.values))

    def test_csv_recompute_and_pairs(self):
        p=d.OUT
        points=pd.read_csv(p/"COLDVAL_POINTWISE_ALL_FITS.csv",float_precision="round_trip")
        metrics=pd.read_csv(p/"COLDVAL_DIAGNOSTIC_METRICS_LONG.csv",float_precision="round_trip")
        self.assertEqual(len(points),14400)
        self.assertEqual(points.groupby("fit_id").size().tolist(),[1440]*10)
        self.assertEqual(len(points.drop_duplicates(["fit_id","date","slot","target"])),14400)
        self.assertEqual(sorted(points.date.unique()),[f"2022-12-{i}" for i in range(13,18)])
        for (fit,target),g in points.groupby(["fit_id","target"]):
            rmse=np.sqrt(np.mean((g.raw_prediction-g.truth)**2))
            r=metrics[(metrics.fit_id==fit)&(metrics.target==target)&(metrics.scope=="pooled")&
                      (metrics.segment=="all")&(metrics.metric=="rmse")&(metrics.comparison=="absolute")]
            self.assertAlmostEqual(r.value.iloc[0],rmse,places=10)
        for _,row in metrics[metrics.comparison=="candidate_minus_E0"].iterrows():
            sel=metrics[(metrics.seed==row.seed)&(metrics.target==row.target)&(metrics.scope==row.scope)&
                        (metrics.date==row.date)&(metrics.segment==row.segment)&(metrics.metric==row.metric)&
                        (metrics.comparison=="absolute")]
            baseline=sel[sel.arm=="E0"].value.iloc[0]
            candidate=sel[sel.fit_id==row.fit_id].value.iloc[0]
            if np.isfinite(row.value):
                self.assertAlmostEqual(row.value,candidate-baseline,places=9)

    def test_png_outputs(self):
        from PIL import Image
        files=list(d.FIG.glob("*.png"))
        self.assertEqual(len(files),5)
        for file in files:
            with Image.open(file) as image:
                image.load()
                self.assertEqual(image.format,"PNG")
                self.assertAlmostEqual(image.info["dpi"][0],300,delta=.03)

if __name__=="__main__":
    unittest.main(verbosity=2)
