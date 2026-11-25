"""Assert V3.1 cross-file consistency and seal metadata-only review artifacts."""
from collections import Counter
import csv
from datetime import date,timedelta
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED

root=Path(__file__).resolve().parent
req={"START_HERE.md","FINAL_DATA_SPLIT_PROTOCOL_V3_1.md","COMMON_SPLIT_MANIFEST.csv",
     "DAILY_ECF_B2_ASSIGNMENT.csv","OLD_TO_NEW_SPLIT_MAPPING.csv","DATA_ROLE_AND_ACCESS_POLICY.md",
     "CONTEXT_ONLY_DATES.md","PRDFA_H96_WINDOW_AUDIT.md","RAFT_H96_WINDOW_AUDIT.md",
     "A3_WINDOW_CONTRACT_STATUS.md","MULTI_PROJECT_WINDOW_MATRIX.csv","NORMAL_AND_COLD_DAY_COUNTS.csv",
     "DATA_ACCESS_HISTORY_SUMMARY.md","FINAL_FREEZE_RECORD.md"}
payload=req|{"AUTHORIZED_INPUT_INTEGRITY.csv","INPUT_EVIDENCE.json","WINDOW_DATE_AUDIT.csv",
             "freeze_v31.py","seal_review.py"}


def records(name):
    with (root/name).open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def digest(raw):
    return sha256(raw).hexdigest()


common=records("COMMON_SPLIT_MANIFEST.csv")
labels=records("DAILY_ECF_B2_ASSIGNMENT.csv")
mapping=records("OLD_TO_NEW_SPLIT_MAPPING.csv")
assert len(common)==len(labels)==len(mapping)==365
assert [r["date"] for r in common]==[str(date(2022,1,1)+timedelta(days=i)) for i in range(365)]
assert Counter(r["partition"] for r in common)==dict(TRAIN=344,CONTEXT_ONLY=2,VAL=7,FINAL_TEST=12)
assert Counter(r["cold_group"] for r in common if r["cold_group"])=={"Cold-Train":12,"Cold-Val":5,"Cold-Test":3}
assert all(c["date"]==e["date"]==m["date"] and c["partition"]==e["partition"]==m["new_partition"]
           for c,e,m in zip(common,labels,mapping))
assert all((r["partition"]=="CONTEXT_ONLY")==(r["target_allowed"]=="False") for r in common)
assert Counter(r["old_partition"] for r in mapping)=={"Train":263,"Ordinary Val":68,"Cold-Val":3,"Final Test":31}
assert sum(r["old_ordinary_development_touched"]=="True" for r in mapping)==68
assert Counter(r["evaluation_ecf_group"] for r in labels if r["partition"]=="VAL")==dict(COLD=5,EXCLUDED=2)
assert Counter(r["evaluation_ecf_group"] for r in labels if r["partition"]=="FINAL_TEST")==dict(COLD=3,NONCOLD=7,UNKNOWN=2)
assert Counter(r["ecf_b2_frozen"] for r in labels)==dict(COLD=20,NONCOLD=339,UNDETERMINED=6)
matrix=records("MULTI_PROJECT_WINDOW_MATRIX.csv")
detail=records("WINDOW_DATE_AUDIT.csv")
assert len(matrix)==30
assert all(r["target_crosses_partition"]=="False" for r in detail)
for row in matrix:
    if row["model"]=="A3":
        assert row["legal_windows"]=="UNKNOWN_NO_FROZEN_CHIFENG_A3_CONTRACT"
        continue
    scope=[r for r in detail if (r["model"],r["history_steps"],r["split"])==
           (row["model"],row["history_steps"],row["split"])]
    assert len(scope)==int(row["calendar_targets"])
    assert sum(r["geometry_legal"]=="True" for r in scope)==int(row["legal_windows"])
source=json.loads((root/"INPUT_EVIDENCE.json").read_text("utf-8"))
assert source["status"]=="SPLIT_V3_1_FINALIZED" and source["workbook_decode_cap_date"]=="2022-12-19"
assert source["final_test_power_decoded"] is False
assert sum(int(r["power_slots"]) for r in records("AUTHORIZED_INPUT_INTEGRITY.csv"))==33888

manifest=root/"SHA256_MANIFEST.txt"
hashes={n:digest((root/n).read_bytes()) for n in sorted(payload)}
manifest.write_text("".join(f"{h}  {n}\n" for n,h in hashes.items()),encoding="utf-8",newline="\n")
target=root.parent/"PRDFA_H96_WP_SPLIT_V1_1_FINAL_REVIEW.zip"
with ZipFile(target,"w",ZIP_DEFLATED) as z:
    for name in (*hashes,manifest.name):
        z.write(root/name,name)
with ZipFile(target) as z:
    assert z.testzip() is None
    assert set(z.namelist())==set(hashes)|{manifest.name}
    assert all(digest(z.read(n))==h for n,h in hashes.items())
target.with_suffix(".zip.sha256").write_text(f"{digest(target.read_bytes())}  {target.name}\n","ascii")
print(f"PASS: 365 dates, {len(detail)} geometry records, {len(hashes)} hashed payload files")
print(target)

