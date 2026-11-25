"""Exercise the post-fit collector with artificial completed-fit tables only."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
from finalize_results import summarize
from run_first12 import PACK, ROOT, emit, rows

def main():
    whitelist=rows(PACK/'04_FIRST_BATCH_12_FIT_IDS.csv')
    baseline=ROOT.parent/'RAFT_CHIFENG_H96_WP9_20261123/RAFT_LAG96_PER_SEED.csv'
    # Reuse only the comparison identity columns and use artificial scores for every row.
    identities=rows(baseline)
    with TemporaryDirectory() as tmp:
        out=Path(tmp)
        summaries=[]
        for fit in whitelist:
            path=out/'fits'/fit['fit_id']
            path.mkdir(parents=True)
            sample=[dict(checkpoint=r['checkpoint'],epoch=10,
                         domain='Ordinary Val' if r['domain']=='ordinary' else 'Cold-Val',
                         target=r['channel'],mae=1.,rmse=1.,ramp_mae=1.,ramp_rmse=1.)
                    for r in identities if r['mode']==fit['mode'] and r['seed']==fit['seed']]
            emit(path/'CHECKPOINT_METRICS.csv',sample)
            for name in ('step_log.csv','epoch_log.csv','DAILY_METRICS.csv','ECF_GB_STRATIFIED_RESULTS.csv',
                         'CHECKPOINT_SHA256.csv'):
                emit(path/name,[dict(synthetic=True)])
            summaries.append(dict(fit_id=fit['fit_id'],epochs=10,updates=7640,O_epoch=2,C_epoch=8))
        emit(out/'WP11_FIRST_BATCH_12_FIT_RESULTS.csv',summaries)
        event=dict(time='synthetic',fit_id=whitelist[0]['fit_id'],status='verified_skip')
        (out/'DISPATCH_AUDIT.jsonl').write_text(json.dumps(event)+'\n',encoding='utf-8')
        original=rows
        def safe_rows(path):
            if path.name!=baseline.name:
                return original(path)
            return [{**r,**{f'{key}_{metric}':'2' for key in ('raft','lag96')
                            for metric in ('mae','rmse','ramp_mae')}} for r in identities]
        with patch('finalize_results.rows',side_effect=safe_rows):
            summarize(out,whitelist)
        assert len(rows(out/'PAIRED_R1A_AND_LAG96_RESULTS.csv'))==108
        assert all(float(x['lag96_rmse'])==2. for x in rows(out/'PAIRED_R1A_AND_LAG96_RESULTS.csv'))
        assert '50.00%' in (out/'LAG96_BASELINE_COMPARISON.md').read_text(encoding='utf-8')
        assert len(rows(out/'UPDATE_COUNT_BY_FIT.csv'))==12
        assert len(rows(out/'RAMP_AND_PV_DAY_NIGHT_RESULTS.csv'))==108
        assert rows(out/'FAILED_OR_SKIPPED_TASKS.csv')[0]['status']=='verified_skip'
    print('PASS synthetic post-fit aggregation with all 12 whitelist identities and 108 checkpoint/domain/target rows')

if __name__=='__main__':
    main()

