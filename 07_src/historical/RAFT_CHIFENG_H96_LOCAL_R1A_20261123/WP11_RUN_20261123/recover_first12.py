
"""Repair the review-approved first-fit metadata failure and resume the same whitelist."""
import argparse
import contextlib
import io
import msvcrt
import pickletools
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile

import run_first12 as run

ORIGINAL_RUNNER = '55eebf1fb14e6e77b6f6a3d16f260054383bf84858212b90bc38c1c2fc941c00'
FIXED_RUNNER = '681f43eee1c4eacf28236f87c81b38181c29c70d07424113d29013e37465e324'
FIRST_FIT = 'WP11__Uni-Wind__L720__m20__lr0.0001__s0'
LEGACY_HASHES = {
    'O': '62aee1b9789c282469b451e408f2a08eb92702669ef0f77067b7b05f01aa54e5',
    'C': 'd412e5d6acfcf818391733340b9b5f8eb6782673156c75c13ca0fc7d2b4d6065',
    'final': 'dc9678fc41e950c6590f27f728188f2fb6785f22f946ac117d4d01e210a171f0',
}
VERSION_ERROR = 'Unsupported class torch.torch_version.TorchVersion'
REPAIR = 'WP11-RUN V1.1 checkpoint metadata recovery'

def convert_checkpoint(path):
    """Replace the exact protocol-2 TorchVersion constructor with its literal value."""
    out = io.BytesIO()
    with ZipFile(path) as before, ZipFile(out, 'w') as after:
        members = [n for n in before.namelist() if n.endswith('/data.pkl')]
        if len(members) != 1:
            raise ValueError('Expected a single checkpoint pickle member')
        for info in before.infolist():
            data = before.read(info)
            if info.filename == members[0]:
                ops = list(pickletools.genops(data))
                match = [i for i, (_, arg, _) in enumerate(ops)
                         if arg == 'torch.torch_version TorchVersion']
                if len(match) != 1 or ops[0][1] != 2:
                    raise ValueError('Unexpected version serialization layout')
                i = match[0]
                part = ops[i:i+9]
                names = [op.name for op, _, _ in part]
                memo = ('BINPUT','LONG_BINPUT')
                if (len(names)!=9 or names[0]!='GLOBAL' or names[1] not in memo
                    or names[2]!='BINUNICODE' or part[2][1]!=str(run.torch.__version__)
                    or names[3] not in memo or names[4]!='TUPLE1'
                    or names[5] not in memo or names[6]!='NEWOBJ' or names[7] not in memo):
                    raise ValueError('Unexpected TorchVersion constructor')
                removed = {part[1][1],part[5][1]}
                if any(op.name in ('GET','BINGET','LONG_BINGET') and arg in removed
                       for op,arg,_ in ops):
                    raise ValueError('Version constructor memo is reused')
                data = (data[:part[0][2]] + data[part[2][2]:part[4][2]]
                        + data[part[7][2]:])
            after.writestr(info, data)
    out.seek(0)
    return out

def preflight():
    listing, env = run.preflight()
    if env['runner_sha256'] != FIXED_RUNNER or listing[0]['fit_id'] != FIRST_FIT:
        raise PermissionError('Patched Runner or first Fit changed')
    gate = run.OUT/'dryrun/PASSED.json'
    receipt = run.read(gate)
    # This exact one-line patch only normalizes serialization metadata.
    env['runner_sha256'] = ORIGINAL_RUNNER
    if (receipt['env'] != env or receipt['mode_list'] != list(run.MODES)
        or receipt['optimizer_updates'] != 0
        or receipt['dryrun_results_sha256'] != run.file_digest(gate.parent/'DRYRUN_MODE_RESULTS.csv')):
        raise PermissionError('Original Dry-run gate does not match')
    binding = dict(**env, manual_batch=run.BATCH_NAME,
                   dryrun_receipt_sha256=run.file_digest(gate), frozen_hashes=run.FROZEN)
    return listing, env, binding

def inspect_fit(path, failure_path, binding):
    failure = run.read(failure_path)
    reserved = run.read(path/'FIT_RECEIPT.json')
    if (failure['fit_id']!=FIRST_FIT or failure['completed']!=0
        or VERSION_ERROR not in failure['error'] or reserved['status']!='reserved'
        or reserved['fit_id']!=FIRST_FIT or reserved['binding']!=binding):
        raise ValueError('Failure or prior reservation differs from the recovery scope')
    epochs = run.rows(path/'epoch_log.csv')
    steps = run.rows(path/'step_log.csv')
    if len(epochs)!=run.EPOCHS or len(steps)!=run.TOTAL:
        raise ValueError('Fit logs are incomplete')
    for e, epoch in enumerate(epochs,1):
        if (int(epoch['epoch']),int(epoch['optimizer_update_count']))!=(e,e*run.STEPS):
            raise ValueError('Epoch update count differs')
        block = steps[(e-1)*run.STEPS:e*run.STEPS]
        indexes=[]
        for j,line in enumerate(block,1):
            index=[int(i) for i in line['raw_query_index'].split('|')]
            if (line['fit_id']!=FIRST_FIT or int(line['epoch'])!=e or int(line['step'])!=j
                or int(line['optimizer_update_count'])!=(e-1)*run.STEPS+j
                or len(index)!=(17 if j==run.STEPS else 32)
                or line['finite_loss']!='True' or line['finite_gradients']!='True'):
                raise ValueError('Step identity differs')
            indexes.extend(index)
        run.check_epoch(run.torch.tensor(indexes),e*run.STEPS,e)
    best=lambda field: min(epochs,key=lambda row:float(row[field]))
    selected={'O':int(best('ordinary_val_normalized_mse')['epoch']),
              'C':int(best('cold_val_normalized_mse')['epoch']),'final':run.EPOCHS}
    payloads={}
    hashes={}
    for slot,h in LEGACY_HASHES.items():
        p=run.locked(path/'checkpoint'/f'{slot}.pt')
        if run.file_digest(p)!=h:
            raise ValueError(f'Original checkpoint fingerprint differs: {slot}')
        corrected=convert_checkpoint(p)
        state=run.torch.load(corrected,weights_only=True,map_location='cpu')
        e=selected[slot]
        epoch=epochs[e-1]
        if (state['binding']!=binding or state['epoch']!=e
            or state['scores']!={'O':float(epoch['ordinary_val_normalized_mse']),
                                'C':float(epoch['cold_val_normalized_mse'])}
            or {int(v['step']) for v in state['optimizer']['state'].values()}!={e*run.STEPS}
            or state['identity']!={'mode':'Uni-Wind','length':720,'m':20,'seed':0,'variant':'full'}):
            raise ValueError(f'Checkpoint provenance differs: {slot}')
        model=run.RAFT(720,1,20)
        model.load_state_dict(state['model'],strict=True)
        for tensor in model.state_dict().values():
            run.finite(tensor)
        payloads[slot]=(corrected.getvalue(),state,run.digest_state(model))
        hashes[slot]=h
    return epochs, selected, payloads, hashes

@contextlib.contextmanager
def batch_lock():
    with (run.OUT/'manual_dispatch.lock').open('a+b') as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        try:
            yield
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)

def recover(path,failure_path,archive,row,binding):
    epochs,selected,payloads,hashes=inspect_fit(path,failure_path,binding)
    stage=archive/'staged_fit'
    stage.mkdir(parents=True,exist_ok=False)
    (stage/'checkpoint').mkdir()
    for name in ('epoch_log.csv','step_log.csv'):
        (stage/name).write_bytes((path/name).read_bytes())
    spec=run.Fit('Uni-Wind',720,20,0)
    ck=run.Checkpoints(stage/'checkpoint',spec,binding,restore_only=True)
    model=run.seed_model('Uni-Wind',0).eval()
    records=[]
    for slot,(blob,info,weights) in payloads.items():
        dest=stage/'checkpoint'/f'{slot}.pt'
        dest.write_bytes(blob)
        ck.restore(slot,model)
        if run.digest_state(model)!=weights:
            raise ValueError(f'Restored weights differ: {slot}')
        records.append(dict(slot=slot,epoch=info['epoch'],file_sha256=run.file_digest(dest),
            weight_sha256=weights,ordinary_mse=info['scores']['O'],cold_mse=info['scores']['C']))
    run.emit(stage/'CHECKPOINT_SHA256.csv',records)
    power,mask,_=run.decode_phys(run.asset_bytes(),run.PHYS_SHA)
    labels=run.development_strata(run.check_labels(run.locked(run.LABEL_PATH).read_bytes()))
    raw=run.channel_values(power,'Uni-Wind')
    scaler=run.Scaler.fit_train(raw[:run.N])
    for _,info,_ in payloads.values():
        if scaler.mean.tolist()!=info['scaler_mean'] or scaler.scale.tolist()!=info['scaler_scale']:
            raise ValueError('Stored Train scaler differs')
    values=run.torch.from_numpy(scaler.transform(raw))
    bank=run.exact_bank(values[:run.N])
    dev={}
    for domain in ('Ordinary Val','Cold-Val'):
        x,y,dates=run.dev_windows(values,domain)
        dev[domain]=(x,y,dates,run.valid_cache(x,bank))
    del bank
    run.finish_report(stage,spec,ck,model,scaler,dev,labels,mask)
    log_path=run.OUT/'DISPATCH_AUDIT.jsonl'
    import json
    events=[json.loads(line) for line in log_path.read_text(encoding='utf-8').splitlines()
            if line.strip()]
    start=next(e for e in events if e.get('fit_id')==FIRST_FIT and e.get('status')=='start')
    stop=run.read(failure_path)
    elapsed=(datetime.fromisoformat(stop['time'])-datetime.fromisoformat(start['time'])).total_seconds()
    summary=dict(fit_id=FIRST_FIT,mode='Uni-Wind',lr=run.LR,seed=0,epochs=run.EPOCHS,
        updates=run.TOTAL,O_epoch=selected['O'],C_epoch=selected['C'],train_search_seconds=None,
        fit_seconds=elapsed,rss_bytes=None,process_peak_bytes=None,
        allocated=round(max(float(e['cuda_allocated_peak_mb']) for e in epochs)*2**20),
        reserved=round(max(float(e['cuda_reserved_peak_mb']) for e in epochs)*2**20))
    run.write_record(stage/'CHECKPOINT_RECOVERY.json',dict(reason=REPAIR,time=run.now(),
        legacy_checkpoint_sha256=hashes,recovered_checkpoints=records,
        original_runner_sha256=ORIGINAL_RUNNER,patched_runner_sha256=FIXED_RUNNER,
        recovery_runner_sha256=run.file_digest(Path(__file__).resolve()),new_optimizer_updates=0,
        timing='Original start-to-stop; training-retrieval-only duration and process memory unrecorded'))
    digests={p.relative_to(stage).as_posix():run.file_digest(p) for p in stage.rglob('*') if p.is_file()}
    run.write_record(stage/'FIT_RECEIPT.json',dict(status='complete',fit_id=FIRST_FIT,binding=binding,
                     summary=summary,outputs_sha256=digests))
    run.verify_completed(stage,row,binding)
    original=archive/'original_fit'
    if original.exists() or (archive/failure_path.name).exists():
        raise FileExistsError('Recovery evidence already exists')
    path.rename(original)
    try:
        stage.rename(path)
    except BaseException:
        original.rename(path)
        raise
    failure_path.rename(archive/failure_path.name)
    with log_path.open('a',encoding='utf-8') as stream:
        stream.write(json.dumps(dict(time=run.now(),fit_id=FIRST_FIT,status='recovered',
                     receipt_sha256=run.file_digest(path/'FIT_RECEIPT.json')))+'\n')
    print('Recovered first Fit without optimizer updates. Verified complete receipt.',flush=True)

def main():
    cli=argparse.ArgumentParser(allow_abbrev=False)
    cmd=cli.add_mutually_exclusive_group(required=True)
    cmd.add_argument('--check',action='store_true')
    cmd.add_argument('--recover-and-resume',choices=[run.BATCH_NAME])
    args=cli.parse_args()
    listing,env,binding=preflight()
    path=run.OUT/'fits'/FIRST_FIT
    failed=run.OUT/'FORMAL_BATCH_FAILED.json'
    archive=run.OUT/'FIRST_FIT_RECOVERY'
    if args.check:
        _,slots,_,_=inspect_fit(path,failed,binding)
        print(f'PASS: 7,640 logged updates; safe strict loads and provenance: {slots}. No data evaluation or fitting.')
        return
    with batch_lock():
        if failed.exists():
            recover(path,failed,archive,listing[0],binding)
        elif not (archive/'FORMAL_BATCH_FAILED.json').is_file():
            raise PermissionError('Expected historical failure evidence')
        run.verify_completed(path,listing[0],binding)
        run.gc.collect()
        run.torch.cuda.empty_cache()
        run.formal(listing,env)

if __name__ == '__main__':
    main()
