"""Rebuild V3.1 metadata. This program emits no source-load observations."""
from collections import Counter
from datetime import date, datetime, time, timedelta
from hashlib import sha256
from itertools import islice
import csv
import io
import json
import math
from pathlib import Path
import struct

from openpyxl import load_workbook

OUT=Path(__file__).resolve().parent
ROOT=OUT.parent
AUDIT=ROOT/"WP_SPLIT_V1_0"
SOURCE=Path("C:/Users/fudih/Desktop/chifeng1.xlsx")
START=date(2022,1,1)
DEV_END=date(2022,12,19)
TEST_START=date(2022,12,20)
DAY=timedelta(days=1)
QUARTER=timedelta(minutes=15)
DAYS=[START+i*DAY for i in range(365)]
H=96
META=["日期","时间","气温℃","湿度%","气压hPa","降水量mm/h","地面风速m/s",
      "风向°","散射辐射W/m^2","风电功率","光伏功率","负荷"]
RAW_HISTORICAL_SHA="8a3e1fd5d07711e6943168f463175939e26613181ba2da7f6b62f18d56ddf265"
LABEL_SHA="f0bce9b04a5f40c4d230630860ec835a6d8240719d49744c11edeaff7def1e1e"


def sha(data):
    return sha256(data).hexdigest()


def save(name, rows):
    columns=list(dict.fromkeys(k for r in rows for k in r))
    with (OUT/name).open("w",newline="",encoding="utf-8-sig") as f:
        out=csv.DictWriter(f,columns)
        out.writeheader()
        out.writerows(rows)


def read_ledger():
    source=AUDIT/"ECF_B2_DAILY_LEDGER.csv"
    raw=source.read_bytes()
    manifest={n:h for h,n in (line.split("  ",1) for line in
                            (AUDIT/"SHA256_MANIFEST.txt").read_text("utf-8").splitlines())}
    assert sha(raw)==manifest[source.name]
    rows=list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    assert [r["date"] for r in rows]==[str(d) for d in DAYS]
    assert {r["source_sha256"] for r in rows}=={LABEL_SHA}
    assert Counter(r["ecf_b2"] for r in rows)=={"COLD":20,"NONCOLD":339,"UNDETERMINED":6}
    return rows,sha(raw)


def partition(d):
    if d<=date(2022,12,10):
        return "TRAIN"
    if d<=date(2022,12,12):
        return "CONTEXT_ONLY"
    if d<TEST_START:
        return "VAL"
    return "FINAL_TEST"


def check_input_prefix():
    """Decode exactly the authorized chronological row prefix of the registered sheet."""
    n=(DEV_END-START).days+1
    cutoff=n*H
    doc=load_workbook(SOURCE,read_only=True,data_only=True)
    hashes={k:sha256() for k in ("TRAIN","CONTEXT_ONLY","VAL")}
    point_counts=Counter()
    weather_hour_counts=Counter()
    first_power,last_power={},{}
    weather_group=None
    try:
        sheet=doc["Sheet1"]
        ix=[0,1,*range(10,20)]
        # islice stops at the last authorized row without requesting the next row.
        prefix=islice(sheet.iter_rows(min_row=1,max_col=20,values_only=True),cutoff+1)
        header=next(prefix)
        assert [header[k] for k in ix]==META
        origin=datetime.combine(START,time())
        for i,row in enumerate(prefix):
            raw_date,raw_time=(row[k] for k in ix[:2])
            d=raw_date.date() if isinstance(raw_date,datetime) else date.fromisoformat(str(raw_date))
            t=raw_time if isinstance(raw_time,time) else time.fromisoformat(str(raw_time))
            stamp=datetime.combine(d,t)
            assert stamp==origin+i*QUARTER and d<=DEV_END, (i,stamp)
            values=tuple(row[k] for k in ix[2:])
            assert all(isinstance(v,(int,float)) and math.isfinite(v) for v in values),(i,stamp)
            # Seven raw weather fields. Wind direction yields two frozen sin/cos features.
            weather=values[:7]
            role=partition(d)
            if i%4==0:
                weather_group=weather
                weather_hour_counts[role]+=1
            else:
                assert weather==weather_group,(i,stamp)
            assert role in hashes
            point_counts[role]+=1
            first_power.setdefault(role,stamp.isoformat())
            last_power[role]=stamp.isoformat()
            hashes[role].update(stamp.isoformat().encode("ascii")+struct.pack("<10d",*values))
    finally:
        doc.close()
    assert point_counts=={"TRAIN":344*H,"CONTEXT_ONLY":2*H,"VAL":7*H}
    checks=[]
    for role in hashes:
        checks.append(dict(role=role,first=first_power[role],last=last_power[role],
                           power_slots=point_counts[role],finite_power_channels=3,
                           native_weather_hours=weather_hour_counts[role],raw_weather_fields=7,
                           effective_weather_fields=8,quarter_grid="PASS",hourly_zoh="PASS",
                           selected_prefix_sha256=hashes[role].hexdigest()))
    return checks


def build_manifest(frozen):
    common=[]
    assignment=[]
    old_new=[]
    for d,label in zip(DAYS,frozen):
        group=partition(d)
        valid=label["ecf_valid"]=="True"
        cold=valid and label["ecf_b2"]=="COLD"
        aux=d in (date(2022,12,18),date(2022,12,19))
        target=group!="CONTEXT_ONLY"
        stratification=target and not aux and valid
        stratum=("COLD" if cold else "NONCOLD") if stratification else "EXCLUDED" if aux or not target else "UNKNOWN"
        previous=d-DAY
        state=("VAL_AUXILIARY_TARGETS" if aux else
               "CONTEXT_ONLY / PURGE_TARGETS" if not target else group)
        old=label["old_project_split"]
        cold_group={"TRAIN":"Cold-Train","VAL":"Cold-Val","FINAL_TEST":"Cold-Test"}.get(group,"") if cold else ""
        observed="SEALED_VALUES_NOT_CHECKED" if group=="FINAL_TEST" else "AUTHORIZED_PREFIX_INDEX_VERIFIED"
        record=dict(date=d,partition=group,data_role=state,
            target_allowed=target,fit_target=(group=="TRAIN"),
            val_overall_target=(group=="VAL"),test_overall_target=(group=="FINAL_TEST"),
            cold_group=cold_group,ecf_stratification_eligible=stratification,
            evaluation_ecf_group=stratum,power_value_audit=observed,
            history_as_of_allowed=True,history_access_rule="observed_by_issue_only",
            issue_local=f"{previous}T23:45:00+08:00", target_start_local=f"{d}T00:00:00+08:00",
            target_last_local=f"{d}T23:45:00+08:00",old_partition=old,
            old_ordinary_development_touched=old=="Ordinary Val")
        common.append(record)
        assignment.append(dict(date=d,partition=group,role=state,ecf_b2_frozen=label["ecf_b2"],
            frozen_valid=valid,frozen_invalid_reason=label["invalid_reason"],ecf_stratification_eligible=stratification,
            evaluation_ecf_group=stratum,cold_group=cold_group,frozen_support_required=label["support_required"],
            frozen_support_used=label["actual_forward_temperature_used"],source_version=label["version"],
            label_source_sha256=label["source_sha256"],gb_trigger_end_day_unchanged=label["gb_trigger_end_day"],
            gb_impact_unchanged=label["gb_impact"]))
        old_new.append(dict(date=d,old_partition=old,new_partition=group,new_role=state,
                            old_ordinary_development_touched=old=="Ordinary Val",
                            final_test_still_sealed=group=="FINAL_TEST"))
    return common,assignment,old_new


def windows(common):
    daily,summary=[],[]
    models=[("PRDFA-CfN",168),*(("RAFT",n) for n in (96,192,336,720))]
    table={"Train":lambda r:r["fit_target"],"Val":lambda r:r["val_overall_target"],
           "Cold-Val":lambda r:r["cold_group"]=="Cold-Val","Test":lambda r:r["test_overall_target"],
           "Cold-Test":lambda r:r["cold_group"]=="Cold-Test"}
    for model,length in models:
        hours_required=(model=="PRDFA-CfN")
        for split,allows in table.items():
            rows=[]
            for i,r in enumerate(common):
                if not allows(r):
                    continue
                t=i*H
                first_history=t-length
                missing=max(0,-first_history)
                earliest_hr_slot=(first_history//4-1)*4 if hours_required else None
                ok=missing==0 and (not hours_required or earliest_hr_slot>=0)
                tested=r["date"]<TEST_START
                begin=datetime.combine(START,time())
                qtime=lambda slot:(begin+slot*QUARTER).isoformat()
                first_excluded=(None if ok else "YEAR_START_HISTORY" if missing else "YEAR_START_WEATHER_CONTEXT")
                row=dict(model=model,history_steps=length,split=split,target=r["date"],history_first_slot=first_history,
                    history_start_local=qtime(first_history),origin_slot=t-1,origin_time_local=qtime(t-1),
                    target_first_slot=t,target_last_slot=t+95,history_power_slots_missing=missing,
                    first_previous_complete_weather_slot=earliest_hr_slot,geometry_legal=ok,
                    excluded_reason=first_excluded,target_crosses_partition=False,history_is_before_target=True,
                    geometry_and_input_status=("MISSING_YEAR_START" if not ok else
                    "VERIFIED_AUTHORIZED_PREFIX" if tested else "GEOMETRY_LEGAL_SEALED_PAYLOAD"),
                    history_may_use_earlier_valid_context=True,
                    target_power_status=r["power_value_audit"])
                rows.append(row)
            daily.extend(rows)
            legal=[r for r in rows if r["geometry_legal"]]
            bank=max(0,344*H-length-H+1) if model=="RAFT" and split=="Train" else ""
            summary.append(dict(model=model,history_steps=length,horizon_steps=H,split=split,
               calendar_targets=len(rows),legal_windows=len(legal),verified_value_windows=sum(
                   r["geometry_and_input_status"]=="VERIFIED_AUTHORIZED_PREFIX" for r in rows),
               sealed_geometry_only_windows=sum(r["geometry_and_input_status"]=="GEOMETRY_LEGAL_SEALED_PAYLOAD" for r in rows),
               excluded_windows=len(rows)-len(legal), first_legal_target=legal[0]["target"],
               last_legal_target=legal[-1]["target"],target_crosses_partition=False,
               history_available_as_of="calendar_as_of_rule; actual publication latency not certified",
               train_only_stride1_bank=bank))
    for split,allows in table.items():
        summary.append(dict(model="A3",split=split,calendar_targets=sum(allows(r) for r in common),
                     legal_windows="UNKNOWN_NO_FROZEN_CHIFENG_A3_CONTRACT",
                     history_available_as_of="UNVERIFIED"))
    return daily,summary


def main():
    frozen,ledger_hash=read_ledger()
    checks=check_input_prefix()
    common,assignment,old_new=build_manifest(frozen)
    assert Counter(r["partition"] for r in common)==dict(TRAIN=344,CONTEXT_ONLY=2,VAL=7,FINAL_TEST=12)
    assert Counter(r["cold_group"] for r in assignment if r["cold_group"])=={
        "Cold-Train":12,"Cold-Val":5,"Cold-Test":3}
    for r in assignment:
        if r["role"]=="VAL_AUXILIARY_TARGETS":
            assert r["ecf_b2_frozen"]=="NONCOLD" and r["frozen_valid"] and not r["ecf_stratification_eligible"]
        if r["date"] in (date(2022,12,30),date(2022,12,31)):
            assert not r["frozen_valid"] and r["evaluation_ecf_group"]=="UNKNOWN"
    counts=[]
    for split in ("TRAIN","CONTEXT_ONLY","VAL","FINAL_TEST"):
        scope=[r for r in assignment if r["partition"]==split]
        frozen_count=Counter(r["ecf_b2_frozen"] for r in scope)
        active_count=Counter(r["evaluation_ecf_group"] for r in scope)
        counts.append(dict(partition=split,calendar_days=len(scope),
                target_days=0 if split=="CONTEXT_ONLY" else len(scope),frozen_positive=frozen_count["COLD"],
                frozen_negative=frozen_count["NONCOLD"],frozen_unknown=frozen_count["UNDETERMINED"],
                evaluation_cold=active_count["COLD"],evaluation_noncold=active_count["NONCOLD"],
                evaluation_unknown=active_count["UNKNOWN"],stratum_excluded=active_count["EXCLUDED"],
                cold_dates="|".join(str(r["date"]) for r in scope if r["cold_group"])))
    daily,summary=windows(common)
    expected={"PRDFA-CfN":{168:342},"RAFT":{96:343,192:342,336:340,720:336}}
    for r in summary:
        if r["model"]!="A3":
            assert r["legal_windows"]==({"Train":expected[r["model"]][r["history_steps"]],
                  "Val":7,"Cold-Val":5,"Test":12,"Cold-Test":3}[r["split"]])
    for name,rows in (("COMMON_SPLIT_MANIFEST.csv",common),("DAILY_ECF_B2_ASSIGNMENT.csv",assignment),
        ("OLD_TO_NEW_SPLIT_MAPPING.csv",old_new),("NORMAL_AND_COLD_DAY_COUNTS.csv",counts),
        ("MULTI_PROJECT_WINDOW_MATRIX.csv",summary),("WINDOW_DATE_AUDIT.csv",daily),
        ("AUTHORIZED_INPUT_INTEGRITY.csv",checks)):
        save(name,rows)
    provenance=dict(status="SPLIT_V3_1_FINALIZED", frozen_label_sha256=LABEL_SHA,
                    v1_0_ledger_sha256=ledger_hash,workbook_path=str(SOURCE),sheet="Sheet1",
                    historical_workbook_sha256_not_recomputed=RAW_HISTORICAL_SHA,
                    selected_fields=META,workbook_decode_cap_date=str(DEV_END),
                    workbook_last_row_decoded=1+353*H, final_test_power_decoded=False,
                    no_training_or_inference=True, checks=checks)
    (OUT/"INPUT_EVIDENCE.json").write_text(json.dumps(provenance,ensure_ascii=False,indent=2)+"\n","utf-8")
    print("365 dates; cold 12/5/3; authorized prefix",sum(r["power_slots"] for r in checks),
          "slots; test power sealed.")


if __name__=="__main__":
    main()

