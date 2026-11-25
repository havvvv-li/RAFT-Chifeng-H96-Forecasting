
"""Recovery integration test using only generated development data and a temporary output tree."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from shutil import copytree,copy2
import recover_first12 as recover

run = recover.run
listing,_,binding = recover.preflight()
orig=run.OUT
with TemporaryDirectory() as temp:
    out=Path(temp).resolve()
    old=orig/'fits'/recover.FIRST_FIT
    d=out/'fits'/recover.FIRST_FIT
    copytree(old,d)
    for name in ('DISPATCH_AUDIT.jsonl','FORMAL_BATCH_FAILED.json'):
        copy2(orig/name,out/name)
    failure=out/'FORMAL_BATCH_FAILED.json'
    archive=out/'FIRST_FIT_RECOVERY'
    _,_,states,_=recover.inspect_fit(d,failure,binding)
    state=states['final'][1]
    scaler=run.Scaler(run.np.array(state['scaler_mean']),run.np.array(state['scaler_scale']))
    x=run.np.random.default_rng(182).normal(size=(334*96,3))
    mask=run.np.zeros(len(x),dtype=bool)
    synthetic_labels=out/'synthetic_labels.csv'
    synthetic_labels.write_bytes(b'synthetic')
    labels={dom:{'ECF-B2':[None]*n,'GB/T 20484–2017':[False]*n} for dom,n in [('ordinary',68),('cold',3)]}
    with (patch.object(run,'OUT',out), patch.object(run,'LABEL_PATH',synthetic_labels), patch.object(run,'asset_bytes',return_value=b'synthetic'),
          patch.object(run,'decode_phys',return_value=(x,mask,None)),
          patch.object(run,'check_labels',return_value=[]),
          patch.object(run,'development_strata',return_value=labels),
          patch.object(run.Scaler,'fit_train',return_value=scaler),
          patch.object(run,'onefit',side_effect=AssertionError('Training called during recovery'))):
        recover.recover(d,failure,archive,listing[0],binding)
    assert run.verify_completed(d,listing[0],binding)['updates']==7640
    metrics=run.rows(d/'CHECKPOINT_METRICS.csv')
    assert {(m['checkpoint'],m['domain']) for m in metrics}=={
        (slot,dom) for slot in ['O','C','final'] for dom in ['Ordinary Val','Cold-Val']}
    assert not failure.exists()
    assert all(run.file_digest(archive/'original_fit/checkpoint'/f'{slot}.pt')==sha
               for slot,sha in recover.LEGACY_HASHES.items())
    assert run.read(d/'CHECKPOINT_RECOVERY.json')['new_optimizer_updates']==0
print('PASS: synthetic evaluation, all six checkpoint/domain pairs, completion receipt, original archive and zero fitting.')
