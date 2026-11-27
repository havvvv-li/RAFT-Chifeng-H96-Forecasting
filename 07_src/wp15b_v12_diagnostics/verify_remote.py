"""Verify archived GitHub blobs and LFS payloads without loading scientific arrays."""
import base64
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
from pathlib import Path
import subprocess
import urllib.request
from PIL import Image

REPO="havvvv-li/RAFT-Chifeng-H96-Forecasting"
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"10_experiments/WP15-B/V1.2/SPLIT_V3.1/2026-11-26_FORMAL/COLDVAL_QUANT_V1.2.1"


def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT)


def main():
    credential=subprocess.run(["git","-c","credential.username=havvvv-li","credential","fill"],
        input="protocol=https\nhost=github.com\nusername=havvvv-li\n\n",text=True,
        capture_output=True,check=True,cwd=ROOT)
    fields=dict(line.split("=",1) for line in credential.stdout.splitlines() if "=" in line)
    auth="Basic "+base64.b64encode((fields["username"]+":"+fields["password"]).encode()).decode()
    def request(url,headers=None,data=None):
        req=urllib.request.Request(url,data=data,headers=headers or {})
        with urllib.request.urlopen(req,timeout=90) as response:return response.read()
    def api(path=""):
        return json.loads(request("https://api.github.com/repos/"+REPO+path,
            {"Authorization":auth,"User-Agent":"RAFT-asset-audit","Accept":"application/vnd.github+json"}))
    assert api()["private"] is True
    head=api("/git/ref/heads/main")["object"]["sha"]
    assert head==git("rev-parse","HEAD").decode().strip()
    tree=api("/git/trees/"+api("/git/commits/"+head)["tree"]["sha"]+"?recursive=1")
    assert not tree["truncated"]
    blobs={row["path"]:row for row in tree["tree"] if row["type"]=="blob"}
    paths={}
    for line in (OUT/"SHA256_MANIFEST.txt").read_text().splitlines():
        sha,path=line.split("  ",1);paths[path]=sha
    changed=git("diff","--name-only","e818c268354ec5d71f2736f40a4bb24afc1ed9ac","HEAD").decode().splitlines()
    for path in changed:
        if path not in paths:paths[path]=hashlib.sha256((ROOT/path).read_bytes()).hexdigest()

    def verify(item):
        path,sha=item
        b=api("/git/blobs/"+blobs[path]["sha"])
        assert b["encoding"]=="base64"
        data=base64.b64decode(b["content"])
        via_lfs=False
        if data.startswith(b"version https://git-lfs.github.com/spec/v1\n"):
            pointer=dict(line.split(" ",1) for line in data.decode().splitlines()[1:])
            assert pointer["oid"]=="sha256:"+sha
            payload=json.dumps({"operation":"download","transfers":["basic"],
                               "objects":[{"oid":sha,"size":int(pointer["size"])}]}).encode()
            response=json.loads(request("https://github.com/"+REPO+".git/info/lfs/objects/batch",
                {"Authorization":auth,"Content-Type":"application/vnd.git-lfs+json",
                 "Accept":"application/vnd.git-lfs+json","User-Agent":"RAFT-asset-audit"},payload))
            obj=response["objects"][0]
            assert obj["oid"]==sha and "error" not in obj
            action=obj["actions"]["download"]
            data=request(action["href"],action.get("header",{}))
            assert len(data)==int(pointer["size"])
            via_lfs=True
        assert hashlib.sha256(data).hexdigest()==sha,path
        assert len(data)==(ROOT/path).stat().st_size,path
        if path.endswith(".png"):
            with Image.open(io.BytesIO(data)) as im:im.load()
        return dict(path=path,bytes=len(data),sha256=sha,git_blob=blobs[path]["sha"],
                    remote_payload_verified=True,lfs_payload_verified=via_lfs)
    with ThreadPoolExecutor(max_workers=4) as pool:
        verified=list(pool.map(verify,paths.items()))
    assert api("/git/ref/heads/main")["object"]["sha"]==head
    receipt_path=OUT/"AUDIT_RECEIPT.json"
    receipt=json.loads(receipt_path.read_text())
    if receipt.get("remote_verification"):
        print(json.dumps(dict(final_remote_head=head,files_verified=len(verified),
                              lfs_verified=sum(x["lfs_payload_verified"] for x in verified),
                              final_test="SEALED")))
        return
    receipt["asset_output_commit"]=head
    receipt["remote_verification"]=dict(private=True,branch="main",verified_head=head,
        method="GitHub blob bytes and authenticated Git LFS download, SHA256 and actual sizes",
        files_verified=len(verified),lfs_payloads_verified=sum(x["lfs_payload_verified"] for x in verified),
        files=verified)
    receipt["receipt_commit_note"]="Receipt is committed after verification; final HEAD is reported separately to avoid self-reference."
    receipt_path.write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf8")
    print(json.dumps(dict(asset_commit=head,files_verified=len(verified),
                          lfs_verified=sum(x["lfs_payload_verified"] for x in verified))))

if __name__=="__main__":main()
