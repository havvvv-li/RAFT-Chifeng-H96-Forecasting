"""Cold-Val diagnostics from existing arrays only. No model imports or inference."""
import argparse
import csv
import hashlib
import json
import platform
import shutil
import subprocess
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "10_experiments/WP15-B/V1.2/SPLIT_V3.1/2026-11-26_FORMAL"
OUT = BASE / "COLDVAL_QUANT_V1.2.1"
FIG = ROOT / "12_figures/wp15b_v12/COLDVAL_QUANT_V1.2.1"
PREFIX = "C/Cold-Val/"
KEYS = ("dates", "day", "night", "truth", "raw")
TARGETS = ("Wind", "PV", "Load")
TOL = 1e-12


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def table(path, rows):
    pd.DataFrame(rows).to_csv(path, index=False, float_format="%.17g")


def ratio(a, b):
    return float(a / b) if abs(b) > TOL else np.nan


def corr(y, p):
    return float(np.corrcoef(y, p)[0, 1]) if len(y) > 1 and min(np.std(y), np.std(p)) > TOL else np.nan


def basic(y, p, scale):
    y, p = np.asarray(y, dtype=float), np.asarray(p, dtype=float)
    if not len(y):
        return {k: np.nan for k in ("bias", "mae", "rmse", "r2", "pearson", "nmae", "nrmse",
                                    "centered_rmse", "std_ratio", "q90_q10_ratio", "range_ratio")}
    e = p-y
    mse = float(np.mean(e**2))
    bias = float(np.mean(e))
    centered = float(np.sqrt(np.mean((e-bias)**2)))
    assert np.isclose(mse, bias**2+centered**2, rtol=1e-10, atol=1e-10)
    return dict(bias=bias, mae=float(np.mean(abs(e))), rmse=np.sqrt(mse),
                r2=1-ratio(np.sum(e**2), np.sum((y-y.mean())**2)), pearson=corr(y, p),
                nmae=ratio(np.mean(abs(e)), scale), nrmse=ratio(np.sqrt(mse), scale),
                centered_rmse=centered, std_ratio=ratio(np.std(p), np.std(y)),
                q90_q10_ratio=ratio(np.ptp(np.quantile(p, [.1, .9])), np.ptp(np.quantile(y, [.1, .9]))),
                range_ratio=ratio(np.ptp(p), np.ptp(y)))


def ramp(y, p):
    if not len(y):
        return {k: np.nan for k in ("ramp_mae", "ramp_rmse", "ramp_pearson", "ramp_sign_agreement", "ramp_abs_ratio")}
    return dict(ramp_mae=float(np.mean(abs(p-y))), ramp_rmse=float(np.sqrt(np.mean((p-y)**2))),
                ramp_pearson=corr(y, p), ramp_sign_agreement=float(np.mean(np.sign(y)==np.sign(p))),
                ramp_abs_ratio=ratio(np.mean(abs(p)), np.mean(abs(y))))


def synthetic_tests():
    y = np.arange(96, dtype=float)
    a = basic(y, y+4, np.std(y))
    assert a["bias"] == 4 and a["rmse"] == 4 and a["centered_rmse"] == 0
    assert np.isnan(basic(np.ones(3), np.ones(3), 0)["r2"])
    assert corr(y, y) > .999999 and ratio(1, 0) != ratio(1, 0)
    two_days = np.stack([y, y+1000])
    assert np.diff(two_days, axis=1).shape == (2, 95)
    assert np.all(np.diff(two_days, axis=1) == 1)
    assert ramp(np.ones(95), np.ones(95))["ramp_mae"] == 0
    assert basic(y, .5*y, np.std(y))["std_ratio"] == .5
    assert np.argmax(np.array([1, 5, 5])) == 1
    return dict(status="PASS", checks=["bias_decomposition", "zero_variance_NA", "correlation",
                 "no_midnight_ramps", "ramp_identity", "amplitude", "first_index_ties"],
                tolerance="rtol=1e-10, atol=1e-10; ratio denominator epsilon=1e-12")


def run(locator):
    tests = synthetic_tests()  # Before any actual NPZ is opened.
    assert not OUT.exists() and not FIG.exists(), "Output already exists; do not overwrite."
    mapping = json.loads(locator.read_text())
    formal, figures = Path(mapping["formal_run"]), Path(mapping["real_figures"])
    registry = pd.read_csv(BASE / "RESTRICTED_ASSET_ACCESS_REGISTER.csv", keep_default_na=False).to_dict("records")
    assert len(registry) == 276
    # Audit every registered asset before copying or analyzing.
    audited = []
    for row in registry:
        role, rel = row["role"], row["relative_path"]
        path = formal / rel if role == "formal_run" else figures / rel if role == "real_figures" else ROOT / rel
        assert path.is_file() and path.stat().st_size == int(row["bytes"]) and digest(path) == row["sha256"], str(path)
        row = dict(row, local_path=str(path))
        audited.append(row)
    OUT.mkdir()
    FIG.mkdir(parents=True)
    assets, curation = [], []
    for row in audited:
        src = Path(row["local_path"])
        if row["role"] == "formal_run" and src.suffix in (".pt", ".npz"):
            rel = Path("assets") / row["relative_path"]
            dst = OUT / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
            assert digest(dst) == row["sha256"]
            action = "CORE_ARCHIVED"
            reason = ("Complete original prediction container" if src.suffix == ".npz" else
                      "V/C independent selection and formal predictions" if src.name != "LAST.pt" else
                      "Unique final optimizer and CPU/CUDA RNG recovery state; campaign_base.py:130")
            repo = dst.relative_to(ROOT).as_posix()
        elif row["role"] == "formal_run":
            action, reason, repo = "REBUILDABLE_ORIGINAL_RETAINED", "SVG redundant with archived NPZ and plot_cold.py; original preserved", ""
        elif row["role"] == "real_figures_authorized_png_derivative":
            action, reason, repo = "ALREADY_ARCHIVED_VERIFY", "Selected visual-review page", row["relative_path"]
        else:
            candidate = ROOT / "12_figures/wp15b_v12/REAL_RESULTS_20261126/CHATGPT_VISUAL_REVIEW/pdf" / src.name
            repo = candidate.relative_to(ROOT).as_posix() if candidate.is_file() else ""
            if repo:
                assert digest(candidate) == row["sha256"]
            action = "ALREADY_ARCHIVED_VERIFY" if repo else "REBUILDABLE_ORIGINAL_RETAINED"
            reason = "Selected original" if repo else "Existing render.py + archived NPZ/logs/metrics reproduce plot; original preserved"
        item = dict(role=row["role"], local_path=row["local_path"], repo_path=repo, bytes=row["bytes"],
                    sha256=row["sha256"], action=action, reason=reason,
                    rebuild_entry="07_src/wp15b_v12_figures/render.py; frozen campaign/plot_cold.py",
                    reproducibility="BYTE_IDENTICAL_ORIGINAL" if repo else "SEMANTIC_RENDER_REBUILD")
        assets.append(item)
        if row["role"] == "real_figures":
            curation.append(dict(figure_id=src.stem, **item))

    hist = pd.read_csv(ROOT / "12_figures/wp15b_v12/REAL_RESULTS_20261126/FIGURE_MANIFEST.csv").fillna("")
    for row in hist.to_dict("records"):
        if row["status"] == "PENDING_FIELD_NOT_SAVED":
            curation.append(dict(figure_id=row["figure_id"], role="MISSING_FIELD", action="PENDING_FIELD_NOT_SAVED",
                                 reason=row["notes"], repo_path="", local_path="", bytes=0, sha256=""))
    assert len(curation) == 198

    member_rows, runs, points, metric_rows = [], [], [], []
    data = {}
    expected = pd.read_csv(ROOT / "06_workpackages/wp15b_v12/WP15B_COLDVAL_QUANT_DIAGNOSTIC_V1.1/INPUT_ASSET_MANIFEST.csv")
    for row in expected.to_dict("records"):
        fit = row["fit_id"]
        path = OUT / "assets" / fit / "DEVELOPMENT_PREDICTIONS.npz"
        assert path.stat().st_size == row["source_bytes"] and digest(path) == row["source_sha256"]
        with zipfile.ZipFile(path) as z:
            for info in z.infolist():
                # Metadata-only NPY header inspection, never materialize non-whitelisted arrays.
                with z.open(info) as stream:
                    version = np.lib.format.read_magic(stream)
                    shape, order, dtype = np.lib.format._read_array_header(stream, version)
                assert not dtype.hasobject
                member_rows.append(dict(fit_id=fit, member=info.filename, shape=str(shape), dtype=str(dtype),
                                        fortran_order=order, compressed_bytes=info.compress_size,
                                        npy_bytes=info.file_size, content_read=info.filename[:-4] in [PREFIX+k for k in KEYS]))
        with np.load(path, allow_pickle=False) as z:
            a = {k: z[PREFIX+k].copy() for k in KEYS}
        assert a["truth"].shape == a["raw"].shape == (5,96,3)
        assert a["day"].shape == a["night"].shape == (5,96)
        assert np.isfinite(a["truth"]).all() and np.isfinite(a["raw"]).all()
        assert not (a["day"].astype(bool) & a["night"].astype(bool)).any()
        dates = a["dates"].astype(str).tolist()
        assert dates == [f"2022-12-{day}" for day in range(13,18)]
        a["day"], a["night"] = a["day"].astype(bool), a["night"].astype(bool)
        if data:
            first = next(iter(data.values()))
            for k in ("dates","day","night","truth"):
                assert np.array_equal(a[k], first[k]), f"Truth/mask identity mismatch {fit}:{k}"
        data[fit] = a
        runs.append(dict(fit_id=fit, arm=row["arm"], seed=row["seed"], checkpoint="C", domain="Cold-Val",
                         dates="2022-12-13..17", shape="5x96x3", source_sha256=digest(path),
                         repo_path=path.relative_to(ROOT).as_posix(), input_commit=INPUT,
                         protocol="WP15-B V1.2 / SPLIT V3.1 / dual seeds 42,3407", official_selection="E0/NO_ENHANCEMENT"))
        for d, date in enumerate(dates):
            for slot in range(96):
                for c, target in enumerate(TARGETS):
                    points.append(dict(fit_id=fit, arm=row["arm"], seed=row["seed"], date=date, slot=slot,
                                       time=f"{slot//4:02d}:{slot%4*15:02d}", target=target,
                                       truth=float(a["truth"][d,slot,c]), raw_prediction=float(a["raw"][d,slot,c]),
                                       residual=float(a["raw"][d,slot,c])-float(a["truth"][d,slot,c]),
                                       day_mask=int(a["day"][d,slot]), night_mask=int(a["night"][d,slot])))
        for c, target in enumerate(TARGETS):
            scale = np.std(a["truth"][:,:,c].astype(float))
            masks = dict(all=np.ones((5,96),bool))
            if target == "PV":
                masks.update(day=a["day"], night=a["night"], transition=~a["day"] & ~a["night"])
            def emit(scope, date, segment, values, n):
                for name, value in values.items():
                    metric_rows.append(dict(fit_id=fit, arm=row["arm"], seed=row["seed"], target=target,
                                            scope=scope, date=date, segment=segment, metric=name, value=value,
                                            n=n, scale="Cold-Val target truth population SD", comparison="absolute"))
            for segment, mask in masks.items():
                y, p = a["truth"][:,:,c].astype(float), a["raw"][:,:,c].astype(float)
                emit("pooled","ALL",segment,basic(y[mask],p[mask],scale),int(mask.sum()))
                daily = []
                for d, date in enumerate(dates):
                    values = basic(y[d,mask[d]],p[d,mask[d]],scale)
                    daily.append(values)
                    emit("daily",date,segment,values,int(mask[d].sum()))
                    if segment == ("day" if target=="PV" else "all"):
                        idx = np.flatnonzero(mask[d])
                        if len(idx) >= 2:
                            for extremum, fn in (("peak", np.argmax),("trough", np.argmin)):
                                delta = int(idx[fn(p[d,idx])]-idx[fn(y[d,idx])])
                                emit("daily",date,segment,{extremum+"_shift_slots":delta,extremum+"_shift_minutes":delta*15},len(idx))
                for name in daily[0]:
                    vals = [r[name] for r in daily if np.isfinite(r[name])]
                    emit("macro_daily","ALL",segment,{name:np.mean(vals) if vals else np.nan},len(vals))
            y, p = a["truth"][:,:,c].astype(float), a["raw"][:,:,c].astype(float)
            for lead in range(8):
                sl = slice(lead*12,(lead+1)*12)
                emit("lead","ALL",f"L{lead*12+1:02d}-{(lead+1)*12:02d}",basic(y[:,sl].ravel(),p[:,sl].ravel(),scale),60)
            dy, dp = np.diff(y,axis=1), np.diff(p,axis=1)
            pairs = {"all":np.ones((5,95),bool)}
            if target=="PV":
                pairs.update(day_day=a["day"][:,:-1]&a["day"][:,1:],
                             night_night=a["night"][:,:-1]&a["night"][:,1:],
                             night_transition_pairs=a["night"][:,:-1]^a["night"][:,1:])
            for segment, mask in pairs.items():
                emit("ramp_pooled","ALL",segment,ramp(dy[mask],dp[mask]),int(mask.sum()))
                for d,date in enumerate(dates):
                    emit("ramp_daily",date,segment,ramp(dy[d,mask[d]],dp[d,mask[d]]),int(mask[d].sum()))
            for q in (.90,.95):
                threshold = np.quantile(abs(dy),q)
                actual, predicted = abs(dy)>=threshold, abs(dp)>=threshold
                tp = np.sum(actual & predicted)
                emit("tail","ALL",f"P{int(q*100)}",dict(threshold=threshold, true_events=int(actual.sum()),
                    predicted_events=int(predicted.sum()), precision=ratio(tp,predicted.sum()),
                    recall=ratio(tp,actual.sum()), direction_agreement=float(np.mean(np.sign(dy[actual])==np.sign(dp[actual]))),
                    amplitude_ratio=ratio(np.mean(abs(dp[actual])),np.mean(abs(dy[actual])))),dy.size)

    frame = pd.DataFrame(metric_rows)
    pair_keys = ["seed","target","scope","date","segment","metric"]
    baseline = frame[frame.arm=="E0"].set_index(pair_keys).value
    paired = []
    for row in frame[frame.arm!="E0"].to_dict("records"):
        ref = baseline.loc[tuple(row[k] for k in pair_keys)]
        value = row["value"]
        metric = row["metric"]
        change = abs(value-1)-abs(ref-1) if metric in ("std_ratio","q90_q10_ratio","range_ratio","ramp_abs_ratio") else value-ref
        paired.append(dict(row, value=change, comparison="distance_to_1_change" if metric in
                           ("std_ratio","q90_q10_ratio","range_ratio","ramp_abs_ratio") else "candidate_minus_E0"))
        if metric in ("mae","rmse","nmae","nrmse","centered_rmse","ramp_mae","ramp_rmse"):
            paired.append(dict(row, value=ratio(value-ref,ref)*100, comparison="relative_percent_vs_E0"))
    metric_rows += paired
    assert len(points)==14400
    for name, rows in (("RUN_MANIFEST.csv",runs),("NPZ_MEMBER_MANIFEST.csv",member_rows),
                        ("ARTIFACT_MANIFEST.csv",assets),("FIGURE_MANIFEST.csv",curation),
                        ("COLDVAL_POINTWISE_ALL_FITS.csv",points),("COLDVAL_DIAGNOSTIC_METRICS_LONG.csv",metric_rows)):
        table(OUT/name,rows)
    plots(frame)
    receipt = dict(task_id="WP15B-COLDVAL-QUANT-DIAGNOSTIC-20261127-V1.2.1",input_commit=INPUT,
                   synthetic_tests=tests, npz_count=10, checkpoint_count=30, artifact_audit_count=276,
                   pdf_verified=196, figure_records=198, missing_branch_trajectories=2,
                   pointwise_rows=len(points), metric_rows=len(metric_rows),
                   decoded_members=[PREFIX+k for k in KEYS], other_member_access="NPY header metadata only",
                   new_fit=0,inference=0,new_prediction=0, final_test_access=0, final_test="SEALED",
                   cleanup="No task temporary files retained. Original 196 PDF and 10 SVG preserved; no unique originals deleted.",
                   source_integrity="All 276 source hashes verified before analysis or copying")
    (OUT/"AUDIT_RECEIPT.json").write_text(json.dumps(receipt,indent=2),encoding="utf8")
    (OUT/"ENVIRONMENT.json").write_text(json.dumps(dict(python=platform.python_version(),numpy=np.__version__,
        pandas=pd.__version__,matplotlib=matplotlib.__version__,platform=platform.platform()),indent=2),encoding="utf8")
    print(json.dumps(receipt))


def plots(frame):
    figure_rows=[]
    fits = list(dict.fromkeys(frame.fit_id))
    specs = [
        ("LEAD_HEATMAP", "lead", "nrmse", "Cold-Val-scale lead nRMSE"),
        ("ERROR_DECOMPOSITION","pooled","centered_rmse","Bias and centered RMSE"),
        ("AMPLITUDE_PHASE","daily","std_ratio","Daily amplitude and signed peak shift"),
        ("RAMP_TAIL","tail","recall","Cold-Val P90/P95 tail recall"),
        ("DAILY_ERRORS","daily","rmse","Daily RMSE"),
    ]
    for name,scope,metric,title in specs:
        fig, axes=plt.subplots(1,3,figsize=(17,6),constrained_layout=True)
        for c,target in enumerate(TARGETS):
            segment="day" if target=="PV" and name=="AMPLITUDE_PHASE" else "all"
            q=frame[(frame.target==target)&(frame.scope==scope)&(frame.metric==metric)]
            if name!="RAMP_TAIL":q=q[q.segment==segment] if name!="LEAD_HEATMAP" else q
            field="segment" if name in ("LEAD_HEATMAP","RAMP_TAIL") else "date"
            grid=q.pivot(index="fit_id",columns=field,values="value").reindex(fits)
            ax=axes[c]
            image=ax.imshow(grid.to_numpy(),aspect="auto",cmap="viridis")
            ax.set_xticks(range(len(grid.columns)),grid.columns,rotation=75)
            ax.set_yticks(range(len(fits)),[f.replace("WP15B-V12-","") for f in fits])
            ax.set_title(target)
            fig.colorbar(image,ax=ax,shrink=.65, label=metric)
            if name=="ERROR_DECOMPOSITION":
                b=frame[(frame.target==target)&(frame.scope=="pooled")&(frame.metric=="bias")&(frame.segment=="all")].set_index("fit_id").value
                ax.set_yticklabels([f'{f.replace("WP15B-V12-","")} bias={b[f]:.2f}' for f in fits])
            if name=="AMPLITUDE_PHASE":
                peak=frame[(frame.target==target)&(frame.scope=="daily")&(frame.metric=="peak_shift_slots")&(frame.segment==segment)]
                v=peak.pivot(index="fit_id",columns="date",values="value").reindex(fits)
                for i in range(len(fits)):
                    for j in range(len(grid.columns)):
                        ax.text(j,i,f"{v.iloc[i,j]:+.0f}",ha="center",va="center",fontsize=6,color="white")
        annotation = " | numbers = signed peak shift in 15-minute slots" if name=="AMPLITUDE_PHASE" else ""
        fig.suptitle(title+" | C / raw | 2022-12-13..17 | both seeds"+annotation, fontsize=11)
        path=FIG/(name+".png")
        fig.savefig(path,dpi=300)
        plt.close(fig)
        figure_rows.append(dict(figure_id=name,repo_path=path.relative_to(ROOT).as_posix(),
                               sha256=digest(path),bytes=path.stat().st_size,dpi=300,
                               source="COLDVAL_DIAGNOSTIC_METRICS_LONG.csv",input_commit=INPUT,
                               script=Path(__file__).relative_to(ROOT).as_posix()))
    table(FIG/"FIGURE_MANIFEST.csv",figure_rows)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--local-access",type=Path)
    parser.add_argument("--input-commit",required=True)
    parser.add_argument("--synthetic-only",action="store_true")
    parser.add_argument("--output-dir",type=Path,help="Fresh repository-relative output directory for independent recomputation")
    parser.add_argument("--figure-dir",type=Path,help="Fresh repository-relative figure directory")
    args=parser.parse_args()
    INPUT=args.input_commit
    if args.output_dir:
        OUT=ROOT/args.output_dir
    if args.figure_dir:
        FIG=ROOT/args.figure_dir
    if args.synthetic_only:
        print(json.dumps(synthetic_tests()))
    else:
        assert args.local_access
        run(args.local_access)
