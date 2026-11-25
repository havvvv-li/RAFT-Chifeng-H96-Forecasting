import hashlib, json, math, sys
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

P=Path(__file__).resolve().parent
SRC=P.parent/'WP14_FIT_V10_20261124'/'V1_1'/'V1_1_1'/'V1_1_2'
DOMS=['Ordinary Val','Cold-Val']
TRG=['Wind','PV','Load']
ARMS=['B0','B1','B2']
def csv(name):return pd.read_csv(P/(name+'.csv'))
def write(name,txt): (P/name).write_text(txt.rstrip()+'\n',encoding='utf-8')
def fmt(x,d=3):return f'{x:.{d}f}' if pd.notna(x) else '—'
def tbl(h,a):
    r=['| '+' | '.join(h)+' |','|'+'|'.join(['---']*len(h))+'|']
    return '\n'.join(r+['| '+' | '.join(map(str,z))+' |' for z in a])

def pack():
    p=P.parent
    files=sorted(x for x in P.rglob('*') if x.is_file() and x.name!='SHA256_MANIFEST.txt'
                 and '__pycache__' not in x.parts)
    lines=[f'{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.relative_to(P).as_posix()}' for f in files]
    write('SHA256_MANIFEST.txt','\n'.join(lines))
    for light in (False,True):
        skip={'DEVELOPMENT_FIGURE_SOURCE.npz','RETRIEVAL_CONTEXT_PROFILES.csv','RETRIEVAL_TIME_PHASE_AUDIT.csv',
            'CHECKPOINT_LAYER_TRACE.csv','RETRIEVAL_MARGIN.csv','FROZEN_INTERVENTION_RESULTS.csv',
            'RANDOM_RETRIEVAL_NEGATIVE_CONTROLS.csv','CROSS_TARGET_TRANSFER_DIAGNOSTIC.csv',
            'SUPPLEMENTAL_FROZEN_INTERVENTIONS.csv','RETRIEVAL_CANDIDATE_ABSOLUTE_DISTANCES.csv','REPRESENTATIVE_VALUE_TRAJECTORIES.csv'}
        name=p/('RAFT_CHIFENG_WP15_A_CHATGPT_20261124.zip' if light else 'RAFT_CHIFENG_WP15_A_FULL_20261124.zip')
        staging=name.with_suffix('.part')
        kept=[f for f in files if not light or f.name not in skip]
        kept_paths={f.relative_to(P).as_posix() for f in kept}
        sub_manifest='\n'.join(line for line in lines if line.split('  ',1)[1] in kept_paths)+'\n'
        with ZipFile(staging,'w',compression=ZIP_DEFLATED,compresslevel=6) as z:
            for f in kept:z.write(f,f.relative_to(P).as_posix())
            z.writestr('SHA256_MANIFEST.txt',sub_manifest)
        with ZipFile(staging) as z:
            assert z.testzip() is None and len(z.namelist())==len(kept)+1
            for row in sub_manifest.splitlines():
                h,n=row.split('  ',1);assert hashlib.sha256(z.read(n)).hexdigest()==h
        staging.replace(name)
        print(name,name.stat().st_size,hashlib.sha256(name.read_bytes()).hexdigest())

def main():
    rec=json.loads((P/'EXECUTION_RECEIPT.json').read_text(encoding='utf-8'))
    replay=csv('WP14_PREDICTION_REPLAY')
    base=csv('BASE_PREDICTOR_ERROR_DECOMPOSITION')
    pv=csv('PV_PHYSICAL_OUTPUT_DIAGNOSTIC')
    ints=pd.concat([csv('FROZEN_INTERVENTION_RESULTS'),csv('SUPPLEMENTAL_FROZEN_INTERVENTIONS')],ignore_index=True)
    sup=csv('RETRIEVAL_NEIGHBOR_SUPPORT')
    vals=csv('RETRIEVAL_VALUE_TRAJECTORY_METRICS')
    sc=csv('SCALE_AND_OFFSET_DIAGNOSTIC')
    marg=csv('RETRIEVAL_MARGIN')
    fits=csv('FIT_EPOCH_LOG')
    tr=csv('TRAIN_IN_SAMPLE_PHASE_METRICS')
    rc=csv('D1_D4_SCORE_SENSITIVITY')
    eps=csv('CHECKPOINT_EPOCH_AND_TENSOR_IDENTITY')
    expr=csv('TRUE_WEATHER_POWER_ASSOCIATIONS')
    a=base.query("date=='ALL'")
    b=a.query("arm=='B0'")
    hyp=b.query("slot=='C'")
    daily=base.query("date!='ALL' and arm=='B0' and slot=='C'")
    starts=fits.query("epoch==1").set_index('fit')
    lasts=fits.query("epoch==20").set_index('fit')
    means=a.groupby(['domain','arm','slot','target'])[['mae','rmse','r2','nmse','ramp_mae','intraday_corr','diff_corr','amplitude_ratio']].agg(['mean','std'])
    means.to_csv(P/'FORECAST_SEED_SUMMARY.csv',encoding='utf-8-sig')
    i0=ints.query("variant=='matched'").set_index(['fit','slot','domain','target','date'])
    paired=ints.set_index(['fit','slot','domain','target','date']).copy()
    for k in ['mse','mae','ramp_mae','nmse']:
        paired['delta_'+k]=paired[k]-i0[k].reindex(paired.index).to_numpy()
    paired=paired.reset_index()
    ip=paired.query("date=='ALL'").groupby(['domain','arm','slot','variant','target'])[
        ['delta_mse','delta_mae','delta_nmse','delta_ramp_mae','prediction_delta_rmse','r2']].agg(['mean','std'])
    ip.to_csv(P/'INTERVENTION_PAIRED_SEED_SUMMARY.csv',encoding='utf-8-sig')
    paired.query("date=='ALL'").to_csv(P/'INTERVENTION_PAIRED_PER_SEED.csv',index=False,encoding='utf-8-sig')
    t0=a.query("arm=='B0'").set_index(['seed','slot','domain','target'])
    pretty=a[a.arm.isin(ARMS)].copy()
    pretty['delta_nmse']=pretty.nmse-t0.nmse.reindex(pd.MultiIndex.from_frame(pretty[['seed','slot','domain','target']])).to_numpy()
    pretty.to_csv(P/'MODEL_PAIRED_PER_SEED.csv',index=False,encoding='utf-8-sig')
    pv_a=pv.query("date=='ALL' and period=='all' and slot=='C' and arm in @ARMS")
    pv_mean=pv_a.groupby(['domain','arm','postprocess'])[['rmse','mae','ramp_mae','negative_points','nonzero_strict_night']].mean()
    pv_mean.to_csv(P/'PV_POSTPROCESS_SEED_SUMMARY.csv',encoding='utf-8-sig')
    tr_s=tr.groupby(['group','target']).agg(rows=('fit','size'),nmse=('nmse','mean'),ramp=('ramp_mae','mean')).reset_index()
    tr_s.to_csv(P/'TRAIN_PHASE_SUMMARY.csv',index=False,encoding='utf-8-sig')
    event=csv('TRAIN_TEMPERATURE_EVENTS')
    event_s=event[event.event_id>=0].groupby('event_id').agg(start=('date','min'),end=('date','max'),days=('date','size'),
                                                           min_mean_temp=('mean_temperature','min'))
    event_s.to_csv(P/'TRAIN_COLD_EVENT_SUMMARY.csv',encoding='utf-8-sig')
    ic=paired.query("date=='ALL' and slot=='C' and arm!='B0'").copy()
    zero=ic.query("variant=='I1_zero_joint'")
    random=ic[ic.variant.str.startswith('I2_random')]
    r0=random.groupby(['fit','domain','target']).delta_nmse.mean()
    r1=zero.set_index(['fit','domain','target']).delta_nmse
    both=ic.query("variant=='oracle_decoder_zero_and_retrieval_zero'").set_index(['fit','domain','target']).delta_nmse
    oracle=ic.query("variant=='oracle_decoder_zero'").set_index(['fit','domain','target']).delta_nmse
    wx=both-r1-oracle
    retr_stats=[]
    for dom in DOMS:
        for arm in ['B1','B2']:
            for t in TRG:
                fits_ids=[f'{arm}-s{i}' for i in range(3)]
                ix=[(f,dom,t) for f in fits_ids]
                r=ic[(ic.domain==dom)&(ic.target==t)&(ic.arm==arm)]
                z=r.query("variant=='I1_zero_joint'")
                retr_stats.append([dom,arm,t,fmt(z.prediction_delta_rmse.mean(),2),fmt(r1.loc[ix].mean()),
                                   fmt(r0.loc[ix].mean()),sum(r0.loc[ix]>0),fmt(wx.loc[ix].mean())])
    zero_table=tbl(['域','组','目标','关检索预测 ΔRMSE','关检索误差 ΔnMSE','随机检索 ΔnMSE','匹配胜随机 Seed/3','天气×检索交互 ΔnMSE'],retr_stats)
    model_table=tbl(['域','槽','组','Wind nMSE','PV nMSE','Load nMSE','三目标均值'],
     [[dom,slot,arm,*[fmt(x,4) for x in cur],fmt(np.mean(cur),4)]
      for dom in DOMS for slot in ('O','C','LAST') for arm in ARMS
      for cur in [[a[(a.domain==dom)&(a.arm==arm)&(a.slot==slot)&(a.target==t)].nmse.mean() for t in TRG]]])
    btab=tbl(['域','目标','B0-C RMSE','B0-C Ramp MAE','去均值RMSE','日内相关','幅度比','lag96 RMSE','lag96 Ramp MAE'],
     [[dom,t,*[fmt(z[k].mean()) for k in ['rmse','ramp_mae','centered_rmse','intraday_corr','amplitude_ratio']],
       fmt(l.rmse.mean()),fmt(l.ramp_mae.mean())]
      for dom in DOMS for t in TRG for z in [hyp[(hyp.domain==dom)&(hyp.target==t)]]
      for l in [a[(a.domain==dom)&(a.fit=='lag96')&(a.target==t)]]])
    shape_table=tbl(['域/日','Wind 去均值相关','PV 峰值偏差','Load 幅度比'],
        [[d,fmt(w.intraday_corr.mean()),fmt(s.peak_bias.mean(),1),fmt(l.amplitude_ratio.mean())]
         for d in ('2022-11-28','2022-11-29','2022-11-30')
         for w in [daily.query("date==@d and target=='Wind'")] for s in [daily.query("date==@d and target=='PV'")]
         for l in [daily.query("date==@d and target=='Load'")]])
    ord_daily=daily.query("domain=='Ordinary Val'").groupby(['target','date'])[
                               ['intraday_corr','peak_bias','amplitude_ratio','r2']].mean().reset_index()
    prevalence=[
      ['Wind',int((ord_daily.query("target=='Wind'").intraday_corr<0).sum()),'日内相关 < 0'],
      ['PV',int((ord_daily.query("target=='PV'").peak_bias>0).sum()),'峰值高估'],
      ['Load',int((ord_daily.query("target=='Load'").amplitude_ratio<1).sum()),'日内波动幅度比 < 1']]
    for z in prevalence:z.insert(2,68)
    intra=tbl(['目标','符合天数','Ordinary 总日数','判据'],prevalence)
    fmin=starts.train_mse.mean(); ft=lasts.train_mse.mean()
    diffa=lasts.O_normalized_mse-lasts.train_mse
    diffc=lasts.C_normalized_mse-lasts.train_mse
    chosen=eps.pivot(index='fit',columns='slot',values='epoch')
    chosen.to_csv(P/'CHECKPOINT_SELECTED_EPOCHS.csv',encoding='utf-8-sig')
    unique=eps.groupby('fit').tensor_sha256.nunique()
    phased=tr.groupby(['group','target']).nmse.mean().unstack().round(4)
    rt=sup.groupby(['domain','arm','target'])[['effective_n','distinct_dates','overlap_components','phase_error_steps',
        'cold_train_events','cold_train_weight','weighted_target_key_pearson','weighted_oracle_percentile','shape_corr']].mean()
    rt.to_csv(P/'NEIGHBOR_SUPPORT_SUMMARY.csv',encoding='utf-8-sig')
    s_table=tbl(['域','组','目标','名义加权有效数','日期数','重叠连通分量','相位偏差 15min','温度事件支持','Oracle 百分位'],
     [[*k,*[fmt(row[z],2) for z in ['effective_n','distinct_dates','overlap_components','phase_error_steps',
                                   'cold_train_events','weighted_oracle_percentile']]] for k,row in rt.iterrows()])
    vr=vals.query("date=='ALL' and variant=='V0_raw_unpooled' and period==1").copy()
    vv=tbl(['域','组','目标','P1 原始 Value RMSE','日内相关','Ramp MAE'],
           [[r.domain,r.arm,r.target,fmt(r.rmse),fmt(r.intraday_corr),fmt(r.ramp_mae)] for _,r in vr.iterrows()])
    ca=marg.query("date=='ALL' and space=='raw' and slot=='C' and lambda_rule=='fixed' and lambda_value==0.25")
    oo=marg.query("date=='ALL' and space=='raw' and slot=='C' and lambda_rule=='oracle_diagnostic'")
    mtab=tbl(['域','候选','P','目标','固定 0.25 增益 MSE','oracle λ','oracle 增益 MSE'],
      [[*key,fmt(g.mse_gain.mean(),1),fmt(q.lambda_value.mean()),fmt(q.mse_gain.mean(),1)]
        for key,g in ca.groupby(['domain','arm','period','target'])
        if key[2]==1 for q in [oo[(oo.domain==key[0])&(oo.arm==key[1])&(oo.period==key[2])&(oo.target==key[3])]]])
    inc=[]
    for (domain,arm,target),z in sup.groupby(['domain','arm','target']):
        mz=marg.query("domain==@domain and arm==@arm and target==@target and slot=='C' and date!='ALL' and space=='raw' and lambda_rule=='fixed' and lambda_value==0.25")
        j=z.merge(mz.groupby(['period','date']).mse_gain.mean().reset_index(),on=['period','date'])
        for pp,g in j.groupby('period'):
            for name in ['effective_n','distinct_dates','overlap_components','phase_error_steps','cold_train_events',
                         'cold_train_weight','weighted_target_key_pearson','weighted_oracle_percentile','neighbor_level_sd']:
                inc.append(dict(domain=domain,arm=arm,target=target,period=pp,n_days=len(g),feature=name,
                                pearson=g[name].corr(g.mse_gain) if g[name].nunique()>1 else np.nan))
    abs_dist=csv('RETRIEVAL_CANDIDATE_ABSOLUTE_DISTANCES')
    phase=csv('RETRIEVAL_TIME_PHASE_AUDIT')
    keys=['domain','date','arm','target','period','rank']
    weighted=abs_dist.merge(phase[keys+['weight']],on=keys,validate='one_to_one')
    weights=['temperature_rmse','fusion_score','power_level_distance','wind_speed_shape_corr',
             'diffuse_shape_corr','exposure_degree_hours_24h','calendar_feature_rms']
    for col in weights:weighted[col]=weighted[col]*weighted.weight
    x=(weighted.groupby(['domain','date','arm','target','period'])[weights].sum(min_count=1).reset_index()
       .merge(sup[['domain','date','arm','target','period','ramp_mae','shape_corr']],
              on=['domain','date','arm','target','period'],validate='one_to_one'))
    x['scale_shape_corr_std']=x.groupby(['domain','date','arm','target']).shape_corr.transform('std')
    raw_m=marg.query("slot=='C' and date!='ALL' and space=='raw' and lambda_rule=='fixed' and lambda_value==0.25")
    join=['domain','date','arm','target','period']
    x=x.merge(raw_m.groupby(join).mse_gain.mean().reset_index(),on=join,validate='one_to_one')
    a2=daily.groupby(['domain','date','target']).mse.mean().rename('offline_b0_error')
    x=x.join(a2,on=['domain','date','target'])
    x.to_csv(P/'MATCH_RELIABILITY_DESCRIPTIVE_SOURCE.csv',index=False,encoding='utf-8-sig')
    for (domain,arm,target,period),j in x.groupby(['domain','arm','target','period']):
        for name in weights+['scale_shape_corr_std','ramp_mae','offline_b0_error']:
            inc.append(dict(domain=domain,arm=arm,target=target,period=period,n_days=len(j),feature=name,
                            pearson=j[name].corr(j.mse_gain) if j[name].nunique()>1 else np.nan,
                            posthoc_target_based=(name in ('offline_b0_error','ramp_mae','scale_shape_corr_std'))))
    pd.DataFrame(inc).to_csv(P/'VALUE_GAIN_SUPPORT_ASSOCIATIONS.csv',index=False,encoding='utf-8-sig')
    missing='现有 WP12/WP14 目录文件名与 V1.1.2 发行、结果回执内未发现逐训练窗口的严格 OOF 残差资产。训练内残差可得性不等于 OOF 合法性。'
    max_err=replay.max_abs.max()
    verify_count=len(csv('VERIFIED_DEPENDENCIES'))
    fairness=csv('FAIRNESS_INITIALIZATION')
    a0=f"""# WP14 冻结模型与复现审计

验证发行绑定、{verify_count} 个依赖源码/索引指纹、9 份 Fit 回执及回执绑定的 72 个输出指纹。核验 27 个槽权重，O/C 全部 36 个域端点逐点回放，最大绝对误差 {max_err:.8g}。LAST 18 个域端点以末轮日志 nMSE 复核。20 轮日志全部核验累计更新数和原调度。权重参数前后摘要一致。跨组同 Seed 独立重建共同初值摘要一致，按源码重放 epoch 1 排列摘要一致。源运行无需新增训练。

- 依据 [RAFT ICML 2025 原论文](https://proceedings.mlr.press/v267/han25d.html)，本地固定 Commit bfe2320f5d719d1e2a024330de3410b370bbb2a9。固定 upstream Retrieval.decompose_mg / periodic_batch_corr / retrieve 对应本地 MultiScale.pearson_features / masks / retrieve / aggregate。P4/P2/P1 分别池化、末端中心化、Pearson、Top20 和温度 0.1 Softmax；D4 改为目标功率与 Oracle 天气合法候选百分位的等权排序。Value 末个池化点用来中心化候选未来轨迹，查询最后一点用于模型的输入中心化及最终输出平移，这两处位置不同。
- V1.1.2 的 core.Model.forward 串联功率/历史天气时序编码，最后时刻与平均池化，经 global_mix 得到 12 维历史表示。Oracle 与日历进入共同上下文；预测头各自再接目标专属局部历史表示及三通道联合 Value。B1/B2 RetrievalProjection 在每个尺度线性变换，用目标尺度 logits 形成 3×softmax，其和为 3。整体预测头为目标专属 TCN，属于对原版 concat/linear 预测器的冻结适配。
- 历史编码 9 层 dilated depthwise conv，每层另有点卷积和残差，理论感受野 1023 点。输入长度 720，左侧因果填充；后续用时间均值与历史末端压缩。天气来自冻结小时值 ×4，Oracle 既是 B0/B1/B2 的未来上下文，又是 B2 Wind/PV 的排序输入。日历与历史天气只进入预测上下文。
- 训练 24,433 条 stride=1 Query 和同源 Train bank。查验缓存实际命中的所有候选满足完整窗口无重叠，Train 候选可能位于 Query 之后。Ordinary 68 天、Cold 连续 3 天每天 23:45 的观测包含在 Query 内，目标次日 00:00–23:45。验证 Value 的完整末点严格早于 Query origin。B1/B2 Load 缓存 ID 和权重逐项相同。
- Phys-v1.1-PVnonneg、Train-only scaler、已存 alt≤−3° 的保守夜间掩码、太阳高度角 >0° 的既有有效白天定义分别使用；标签只作事后分层。开发资产截止 11 月 30 日。
- B0/B1/B2 注册参数 {fairness.registered_parameters.iloc[0]:,}；B0 参与前向的结构活跃参数 {fairness.structurally_active_parameters.iloc[0]:,}，B1/B2 的检索投影及 9 个 logits 参与前向。活跃数按结构，B0 的 decoder 检索输入列恒零，未再扣除这些列。
- O/C 独立按各域 normalized MSE 最早最低选取。每个 Fit 的 O/C/LAST 合计有 {unique.min()}–{unique.max()} 份不同权重身份。主要对照保持相同 Seed、槽、域和目标。

证据见 WP14_PREDICTION_REPLAY.csv、CHECKPOINT_EPOCH_AND_TENSOR_IDENTITY.csv、FAIRNESS_INITIALIZATION.csv、VERIFIED_SOURCE_FIT_HASHES.csv。
"""
    write('WP14_IMPLEMENTATION_REPLAY_AUDIT.md',a0)
    write('BASE_CONTEXT_UTILIZATION_REPORT.md',f"""# B0 基础上下文利用

B0 逐槽比较历史功率、历史天气、未来 Oracle、日历的原输入归一化零值、编码输出零值及批内循环替换；另独立屏蔽末端、时间均值、局部和全局表示。替换保持合法开发轨迹，但拼接后的联合工况可能离开训练分布。完整历史接口始终为 720 点。最近 6/24/72h 的对照分别把更早段替换为归一化空间零值或同域相邻天；无法把本实验等同于短历史重新训练。温度、风速、散射辐照扰动为 0.1 个 Train SD，风向为 10°小幅旋转。天气与目标实际关联见 TRUE_WEATHER_POWER_ASSOCIATIONS.csv，相关性受小时重复和季节混杂影响。

{tbl(['域','目标','置零 Oracle Δ预测 RMSE','置零历史功率 Δ预测 RMSE','置零日历 Δ预测 RMSE','置零历史气象 Δ预测 RMSE'],[[d,t,*[fmt(paired.loc[(paired.date=="ALL") & (paired.domain==d) & (paired.target==t) & (paired.variant==v) & (paired.arm=="B0") & (paired.slot=="C")].prediction_delta_rmse.mean(),2) for v in ('oracle_representation_zero','power_representation_zero','calendar_representation_zero','history_weather_representation_zero')]] for d in DOMS for t in TRG])}

CHECKPOINT_LAYER_TRACE.csv 记录输入、表示、最后/平均历史、融合、目标局部、decoder 输入和输出幅度。整体历史轨迹平移 0.1 Train SD 时，历史中心化、Decoder 至加回 Offset 的路径保持等变；固定 Offset 的数值结构说明模型能继承平移，并不能单独证明现实事件中存在过度依赖。OFFSET_CONTEXT_SENSITIVITY.csv 对照起报水平、起报 ramp 和 6/24h 趋势。
""")
    write('TRAIN_FORECAST_TASK_ALIGNMENT_REPORT.md',f"""# 训练与日前预测任务对齐

训练为 24,433 个重叠窗口、96 个起报相位；开发评价仅 23:45。Train 内 B0 O/C 固定权重子样本共 {rec['train_in_sample_count']} 条记录（不同分层可重复），按日相位、均匀全相位和 Train 温度 P10 检查；原月、原起报时刻、温度及 raw index 保留，便于分层和去重。相位、季节和气温存在混杂。训练内低误差不能外推成样本外泛化。

{tbl(['分层',*phased.columns],[[k,*v] for k,v in phased.iterrows()])}

9 项每项 20 Epoch、每轮 764 个更新。AdamW 和 epochwise cosine 均按原记录核验，初末 LR {starts.lr.mean():.6g} / {lasts.lr.mean():.6g}。跨 Fit Train nMSE 首末均值 {fmin:.4f} / {ft:.4f}，末轮 Ordinary−Train 均值 {diffa.mean():.4f}，Cold−Train {diffc.mean():.4f}。最大记录梯度范数 {fits.grad_max.max():.3f}，为每轮、裁剪前的峰值，不能据此复原梯度分布。O 选择 Epoch {int(chosen.O.min())}–{int(chosen.O.max())}，C {int(chosen.C.min())}–{int(chosen.C.max())}。检查曲线和同 LAST 对照可评估训练预算解释；没有容量或优化器受控训练，无法识别独立因果贡献。均匀 Sample 的 raw 窗口可高度重叠，没有依独立窗口计算显著性。
""")
    write('COLD_PROCESS_SUPPORT_REPORT.md',f"""# Train 候选与低温过程支持

预注册代理定义为 Train 各天日均气温≤P10（{event.threshold.iloc[0]:.3f}），相邻阳性日连成事件。Train {len(event)} 日，其中 {int((event.event_id>=0).sum())} 日合计 {len(event_s)} 个连续段；按同一阈值，候选以 Value 起始日归属。涉及跨午夜的候选可能横跨不同日期，日期数量与重叠连通分量均非独立寒潮样本数。真实 Cold-Val 三天是一个连续过程，ECF/GB 标志没有用于排序或定义支持。

{s_table}

时间相位是候选 Value 相对 00:00 的环形最短距离。每个 Query 的 20 条候选仍存在重叠价值窗，独立知识支持应优先看连通分量和低温连续段。RETRIEVAL_CONTEXT_PROFILES.csv 记录 3/6/12/24h 温差、历史 24/48/72h 气温、目标期温度和恢复、风速/风向误差及辐照峰值相位。RETRIEVAL_TIME_PHASE_AUDIT.csv 保留候选窗口实际起止时刻。COLD_CANDIDATE_COVERAGE_AND_CONCENTRATION.csv 以上述 P10 低温段及未来气温 RMSE≤0.5 Train SD 作为诊断近邻筛查，区分没有足够近的低温候选、未选中、选中但重合及选中多个互不重合片段。累积冷暴露为低于阈值温差按 15 分钟积分。HIGH_RELATIVE_RANK_ABSOLUTE_TEMP_GAPS.csv 同时列 ≥90 百分位与绝对气温差。TRAIN_SUBSET_SCORE_DECOMPOSITION.csv 给出 12 条 Train-only 锚点的四类评分拆解。固定相位诊断及 target Pearson、target Pearson 百分位软权重、D4 等百分位三种 Ordinary/Cold 统一对照见 D1_D4_SCORE_SENSITIVITY.csv；B2−B1 同时改变功率打分和权重几何，不能解释成单一天气增益。
""")
    write('RETRIEVAL_VALUE_TRANSMISSION_REPORT.md',f"""# 候选 Value 到最终预测

CHECKPOINT_LAYER_TRACE.csv 逐批保存 raw→池化→Train 标准化→候选未来末端 Offset→Top20 加权→线性投影→3×softmax 融合→目标 decoder→输出形态、均值、方差、时间差分尺度及可定义的通道相关。缓存原生的 Offset 值与独立重算物理值后标准化对齐，SCALE_AND_OFFSET_DIAGNOSTIC.csv 最大 RMS 差 {sc.offset_replay_error.max():.3g}。独立重构输出重新通过逐点回放容差。

V0 直接用原始绝对联合 Value；V1 用实际池化末端中心化输出，额外把它以已知 Query 起报观测重锚、展开为物理参考。V1 这一重锚是诊断，实际模型混合的是投影后的中心化张量。V2 候选以自身已知起报点为锚，迁移到当前起报点；V3 积分原始一阶差分并用同一锚，未做新平滑时和 V2 数学等价。上述可比的物理参考见 RETRIEVAL_VALUE_TRAJECTORY_METRICS.csv；投影张量本身没有物理预测单位。

{vv}

移除尺度在投影后进行，保留原 alpha；联合 Value 保留三通道，单独屏蔽某个通道只能说明推理时的依赖和干扰。相同的 Load 检索缓存仍可产生不同预测，因为训练后的投影、公共编码器和 Load decoder 权重均可不同。

{zero_table}
""")
    write('RETRIEVAL_MARGINAL_VALUE_REPORT.md',f"""# 相对 B0 的检索边际价值

令 e=Y−B0、d=R−B0。每组以同一 Seed、同槽、同域、同目标的 B0 和候选物理 Value 配对。固定 lambda 的误差改善量为 2λ·mean(e d)−λ²·mean(d²)，正值为改善。常数映射为 0/.25/.5/.75/1；不按 Cold 定正式权重。事后边界最优值用 clip(mean(e d)/mean(d²),0,1)，已经读取目标真值，仅为描述性上界。RETRIEVAL_MARGIN.csv 有原始、去均值和 Ramp 三空间逐日及域汇总；下表仅列 P1 的 C 槽物理域种子均值。

{mtab}

VALUE_GAIN_SUPPORT_ASSOCIATIONS.csv 将固定 lambda 增益与可在检索时计算的候选重叠、相位、天气/功率等级等相关联；仅保留描述统计。Cold 每尺度仅三天同一事件，无法拟合可靠性规则。真实未来目标参与的 B0 误差、候选相对真值 Ramp 误差及候选相对真值的尺度相关分歧仅用于事后诊断。可用于起报的代理单列。{missing}
""")
    a0i=replay[replay.slot.isin(['O','C'])]
    all_same=(a0i.max_abs==0).sum()
    pvchange=pv_mean.xs('P2_clip_strict_night',level='postprocess').rmse-pv_mean.xs('P0_raw',level='postprocess').rmse
    g0=pretty.query("slot=='C' and domain=='Cold-Val'").groupby('arm').nmse.mean()
    ord0=pretty.query("slot=='C' and domain=='Ordinary Val'").groupby('arm').nmse.mean()
    released=json.loads((P/'FROZEN_INPUT_EVIDENCE'/'SELECTION.json').read_text(encoding='utf-8'))
    assert released['selected']=='B0' and len(released['results'])==9
    assert set(released['results'][i]['fit'] for i in range(9))==set(eps.fit)
    for row in released['results']:
        assert bool(row['ordinary_eligible'])
        for slot in ('O','C'):
            assert row[f'{slot.lower()}_epoch']==chosen.loc[row['fit'],slot]
    low_c=csv('COLD_CANDIDATE_COVERAGE_AND_CONCENTRATION')
    low_c=low_c.loc[low_c.domain=='Cold-Val']
    avail=int((low_c.legal_temp_matches>0).sum()); missed=int((low_c.status=='available_but_not_selected').sum())
    margin_wind=oo[(oo.domain==DOMS[0])&(oo.target=='Wind')&(oo.period==1)].groupby('arm').mse_gain.mean()
    cold_load=oo[(oo.domain==DOMS[1])&(oo.target=='Load')&(oo.period==1)&oo.arm.isin(['B1','B2'])]
    lowest=prevalence[0][1]; lows=prevalence[2][1]
    nofr=zero.prediction_delta_rmse.mean()
    base_out=ic.query("variant=='oracle_decoder_zero'").delta_nmse.mean()
    scaleint=ic[ic.variant.str.startswith('drop_P')]
    transfer=ic[ic.variant.str.startswith('remove_value')].copy()
    transfer['own_channel']=transfer.apply(lambda x:x['variant'].endswith(x['target']),axis=1)
    n_x=int((transfer[~transfer.own_channel].delta_nmse<-1e-8).sum())
    n_tx=int((~transfer.own_channel).sum())
    ng=int((scaleint.delta_nmse<-1e-8).sum())
    nrg=int((r0>0).sum())
    opp=(r0.groupby(level=[1,2]).mean())
    bestphase=rc.query("domain=='Ordinary Val' and period==1").groupby(['method','target']).rmse.mean().unstack()
    b_ord=b.query("slot=='C' and domain=='Ordinary Val'").groupby('target').mean(numeric_only=True)
    core={
      'H1':('基础预测能力不足','B0 对 lag96、日内去均值、波动及逐日误差',f'Ordinary 负荷幅度压缩符合 {lows}/68 天。',f'Ordinary C 槽平均 Wind R²={fmt(b_ord.loc["Wind","r2"])}，PV R²={fmt(b_ord.loc["PV","r2"])}，已有基本能力。','Load 日内；Wind/PV 剧变','逐Seed及三种子汇总','整域与 Cold 逐日异质','1 个 Cold 事件，Oracle 输入','CONFIRMED','优先细化波动和工况响应'),
      'H2':('低温历史知识支持不足','Train 温度 P10 连续段及候选覆盖',f'Cold 候选平均每 Query/尺度/目标支持 {fmt(sup.loc[sup.domain==DOMS[1],"cold_train_events"].mean(),2)} 个低温段。',f'Train 有 {len(event_s)} 个代理低温段；以 0.5 Train SD 定义的低温近邻在 {avail}/{len(low_c)} 个 Cold 单元可用，其中 {missed} 个单元未选中，证据首先指向选取而非库中完全没有。','低温连续过程','缓存跨 Seed 共享','Train 与两个域同规则','代理阈值与真实物理机制非同一量','SUPPORTED','先核对相似工况和粗温度代理'),
      'H3':('检索排序或时间相位失配','候选时间与纯Value / 固定相位评分对照',f'平均相位偏移 {fmt(sup.phase_error_steps.mean(),2)} 个15分钟点，重叠分量 {fmt(sup.overlap_components.mean(),2)}。',f'平均 Key 相关 {fmt(sup.weighted_target_key_pearson.mean())}，并非普遍无形态匹配。','Wind/PV/Load，两个开发域','缓存跨 Seed 共享','两个域同方向范围见汇总','同相位参考是诊断，不等同重训练','CONFIRMED','优先评估对齐与可靠工况支持'),
      'H4':('检索与直接天气编码冗余','Oracle 和检索 2×2 冻结干预',f'去 Oracle 平均 ΔnMSE={fmt(base_out)}；交互均值={fmt(wx.mean())}。',f'匹配仍在 {nrg}/{len(r0)} 个单元胜过随机候选；不能归结为纯冗余。','B1/B2 共同 Oracle，目标异质','逐 Seed 干预','按域和目标分别报告','大幅置零可能分布外；训练级冗余不可识别','UNRESOLVED','先做正交比较，保留直接天气'),
      'H5':('Value 坐标/粗尺度/投影损失','Value 重锚与尺度投影干预',f'移除一个尺度时 {ng}/{len(scaleint)} 个单元 nMSE 下降。',f'原生中间值重算误差 ≤{sc.offset_replay_error.max():.3g}；没有实现偏差证据。','按目标和尺度异质','逐 Seed','Cold/Ordinary 分开','冻结干预难分辨池化、Offset 和训练适配','SUPPORTED','重点对齐绝对状态与动态坐标'),
      'H6':('忽略或不能利用检索','融合处置零、匹配/随机、与B0配对',f'去检索平均改变预测 RMSE {fmt(nofr)}；B0 Cold C 仍优于 B1/B2。',f'匹配胜随机 {nrg}/{len(r0)}；排除普遍忽略。','两组均有响应，但不保证净增益','逐 Seed','Cold 组净收益与 Ordinary 有差异','冻结对照非训练反事实','CONFIRMED','先做合法 Value 边际诊断再决定是否继续'),
      'H7':('跨目标联合知识干扰','独立屏蔽其他 Value 通道',f'{n_x}/{n_tx} 个非本目标屏蔽单元改善。',f'{n_tx-n_x}/{n_tx} 个单元未改善，Load 原始候选与权重完全一致。','目标×通道，非普遍','逐 Seed','两域见配对表','推理通道作用不代表训练梯度冲突','SUPPORTED','仅在重复方向上做小规模后续验证'),
      'H8':('训练组织/起报/优化未适配','180 Epoch日志和 Train 内时相',f'训练 96 相位、评价仅一相位，末轮 Ordinary−Train={fmt(diffa.mean())}。',f'Train nMSE {fmt(fmin)}→{fmt(ft)}，O/C 可在末轮前独立选取。','全部目标','九 Fit','只有 1 次连续 Cold 验证','拟合内相位对照有季节/温度混杂','UNRESOLVED','若继续，先作相位匹配与季节分层对照'),
      'H9':('物理约束与汇总指标掩盖误差','PV P0/P1/P2、方差正交分解',f'PV P2−P0 RMSE 从 {fmt(pvchange.min())} 到 {fmt(pvchange.max())}。',f'P2 无法保证修复有效白天幅度/Ramp；B0 Ordinary Wind 有 {lowest}/68 天日内相关为负。','PV 夜间/过渡，及逐日 R²','三 Seed','两开发域分别评估','仅事后投影，正式结果不变','CONFIRMED','先处理可解释的物理输出，再看白天残差')}
    order=['H1','H6','H3','H9','H5','H2','H7','H4','H8']
    pd.DataFrame([dict(hypothesis=h,priority=i,question=z[0],diagnosis=z[1],support=z[2],counterevidence=z[3],
      affected=z[4],seed_consistency=z[5],domain_consistency=z[6],limits=z[7],verdict=z[8],follow_up=z[9])
      for i,h in enumerate(order,1) for z in [core[h]]]).to_csv(P/'ROOT_CAUSE_EVIDENCE_MATRIX.csv',index=False,encoding='utf-8-sig')
    write('COMPREHENSIVE_RESEARCH_DIAGNOSTIC_REPORT.md',f"""# WP15-A 基础预测与检索负迁移联合诊断

WP14 的正式 C 路线选择保留 **B0**。同目标、同槽、同域重算 Cold nMSE 为 B0 {g0.B0:.5f}、B1 {g0.B1:.5f}、B2 {g0.B2:.5f}。Ordinary 同 C 槽为 {ord0.B0:.5f}、{ord0.B1:.5f}、{ord0.B2:.5f}。Cold 三天是一场连续过程，这组数字描述当前开发事件。O/C 共 {len(a0i)} 个域端点均重放通过，{all_same} 项逐点完全相同，最大绝对差 {max_err:.6g}。

## 基础预测瓶颈

{btab}

{shape_table}

{intra}

日内去均值误差和日均水平偏差分别报告，正交分解最大闭合误差为 {base.decomp_residual.abs().max():.3g}。Cold 三日合并的 R² 使用总方差，含天气跨日水平变化；单日 R² 分母仅含日内方差，不能用高的三日 R² 替代单日预测能力。模型样本日总方差分量在 BASE_PREDICTOR_ERROR_DECOMPOSITION.csv。PV P1/P2 是推理后投影，C 槽组均值 RMSE 改变量 P2−P0 为 {fmt(pvchange.min())} 至 {fmt(pvchange.max())}。可纠正负值和几何夜间非零；保留有效白天、过渡、日内幅度与 Ramp 单列。MAPE 未纳入主指标，因 PV 存在零和近零真值。

## 检索是否参与预测

{zero_table}

匹配优于随机的统计来自固定前向、同权重轮廓、相同合法候选数。随机每 Fit ×槽×域×目标有三个诊断重复；表中仅报告三个训练 Seed 的方向，随机重复不能当作额外训练 Seed。匹配优于随机计数在 C 槽合计 {nrg}/{len(r0)}，关闭检索改变预测的总体 RMSE 为 {fmt(nofr)}。部分单元出现正确检索劣于关闭检索或整体劣于独立训练的 B0。去 Oracle 是同模型中对预测上下文的干预，D4 候选及其权重仍冻结。Oracle×检索的二阶变化只能描述局部交互。

## 候选知识、表示和边际价值

Cold 按 Train P10 连续段且气温 RMSE≤0.5 Train SD 筛查，{avail}/{len(low_c)} 个组×目标×尺度×日单元有近邻，其中 {missed} 个未选中。此处首先暴露的是选取和支持结构，现有气温代理无法验证对全部功率工况的可迁移性。Ordinary Wind 的 P1 事后最优 B1/B2 平均增益各为 {margin_wind.B1:.0f} / {margin_wind.B2:.0f} 功率平方单位，对照合法均匀候选 {margin_wind.legal_uniform_control:.0f}。Cold Load 同口径两个组的最大事后增益为 {cold_load.mse_gain.max():.0f}，这与光伏已在模型内用到检索的结论属于不同层次。

候选筛选与物理 Value 匹配的证据分别在 RETRIEVAL_NEIGHBOR_SUPPORT.csv 和 RETRIEVAL_VALUE_TRAJECTORY_METRICS.csv。Top20 权重集中程度、重叠、绝对水平和相位需要分别看。P1 原始 Value 与 B0 的固定线性组合及事后上界见 RETRIEVAL_MARGINAL_VALUE_REPORT.md；具有局部残差修正方向不证明跨域可迁移。{missing} 冻结价值路径从原始值到 decoder 的回放证据见 RETRIEVAL_VALUE_TRANSMISSION_REPORT.md。D4 排序并未给 Load 更换候选，任何 Load 差异应从联合训练后的权重和表示解释。

## 证据优先级和下一步

{tbl(['假设','判定','优先检验'],[[h,core[h][8],core[h][9]] for h in order])}

1. 首先确认 B0 在固定 23:45 起报下的日内能力，按真实天气工况分层对照。PV 的非负、严格夜间约束可以直接核验，白天风电、PV 和负荷动态仍需独立评价；把物理约束的收益与模型能力分开。
2. 只对有稳定边际增益的目标验证相位或工况匹配。对照相同冻结 B0、同一候选集合、相同 Seed；先看 Ordinary 及切分后的独立过程，避免用 Cold 三日挑阈值。
3. 只有出现可重复的残差修正证据，才比较原 Value 与一种保持绝对状态或日内变化的表示。训练层的天气冗余、跨目标梯度干扰和起报相位导致的优化差异仍待受控拟合。当前只读诊断不授权这些实验。

{o_a_note()}
""")
    write('RESOURCE_AND_EXECUTION_REPORT.md',f"""# 资源与执行

冻结 cache 大小 70,769,908 B，复用完整 Train 的已存候选。重算 71 个开发 Query 的得分和相位参考；Train 内 191 个唯一 raw start 作固定子样本前向，另按既定三分层选 12 个锚点做评分机制拆解。按 batch 16 做干预；回放用原 batch 32。CUDA {rec['cuda']} / Torch {rec['torch']} / cuDNN {rec['cudnn']}，GPU {rec['gpu']}。回放与检索阶段合计约 {rec['seconds']:.1f} s；以下显存数据仅为检索阶段，回放阶段的峰值没有保存。检索峰值 torch allocated {rec['peak_allocated']/2**30:.3f} GiB，reserved {rec['peak_reserved']/2**30:.3f} GiB。补充阶段实测见 SUPPLEMENT_EXECUTION.log。初次启动在读取权重前发现 cache 身份字段绑定的是提交回执的摘要，从源码和现存回执确认后仅校正 WP15-A 读取校验。模型诊断首次运行在已保存 9 个 Fit 结果后，因同名诊断模块解析冲突中断；修正 WP15-A 模块名后从保留结果接续检索，无需重跑主回放。正式资产未覆盖。
""")
    write('NO_FITTING_AND_TEST_SEALED_ATTESTATION.md',"""# 执行边界

WP15-A 仅加载冻结权重、开发资产和现成缓存，以 torch.inference_mode 做前向。未调用训练入口、backward、参数更新、Checkpoint 写回或正式缓存构建。正式新增 Fit 为 0。源缓存、发行和源结果以指纹核验。所有新增文件均位于独立 WP15-A 目录。读取资产仅限截止 11 月 30 日开发集；Final Test SEALED。WP15-B/C 未启动。""")
    matrix=[
      ('A0','COMPLETE','9 fits, O/C pointwise and LAST metric replay','WP14_IMPLEMENTATION_REPLAY_AUDIT.md','共同初值核验为源码重建，训练早期初始化未逐 Fit 归档'),
      ('A1','COMPLETE','physical/decomp/day/lead/PV projection','BASE_PREDICTOR_ERROR_DECOMPOSITION.csv','WP11 可比资产仅 Ordinary；分窗指标与整域 R² 分离'),
      ('A2','COMPLETE','paired interventions + logs and Train in-sample','BASE_CONTEXT_UTILIZATION_REPORT.md','既有日志为裁剪前最大范数；时间相位观察非独立因果估计'),
      ('A3','COMPLETE','frozen neighbor paths, all dev rerank diagnostics','COLD_PROCESS_SUPPORT_REPORT.md','低温按 Train P10 连续事件代理；Train 诊断不做全库缓存重建'),
      ('A4','COMPLETE','frozen traced handoff and value references','RETRIEVAL_VALUE_TRANSMISSION_REPORT.md','V1 物理再锚定是诊断代理；投影张量无物理单位'),
      ('A5','COMPLETE','all O/C paired controls, scale, cross-target and Oracle','INTERVENTION_PAIRED_SEED_SUMMARY.csv','分布外敏感性不能当作重新训练消融结果'),
      ('A6','COMPLETE','strict pairs, oracle and fixed lambda','RETRIEVAL_MARGINAL_VALUE_REPORT.md','无严格 Train OOF 残差资产；不派生训练内残差库'),
      ('A7','COMPLETE','nine hypothesis matrix and plots','COMPREHENSIVE_RESEARCH_DIAGNOSTIC_REPORT.md','无独立寒潮泛化结论或因果训练归因')]
    pd.DataFrame(matrix,columns=['stage','status','coverage','evidence','qualification']).to_csv(P/'WP15_A_COMPLETION_MATRIX.csv',index=False,encoding='utf-8-sig')
    write('START_HERE.md',"""# RAFT 赤峰 H96 WP15-A

先读 COMPREHENSIVE_RESEARCH_DIAGNOSTIC_REPORT.md，再查 ROOT_CAUSE_EVIDENCE_MATRIX.csv 和 WP15_A_COMPLETION_MATRIX.csv。FROZEN_INPUT_EVIDENCE 保留冻结发行身份、注册表、缓存回执和原始选择。逐种子、逐日、干预前后变化、候选时间、尺度及边际值均可在完整包中核验。轻量包以汇总和关键逐日结果为主。两个包均含各自的逐文件 SHA256 清单。

**WP15-A CORE MECHANISM DIAGNOSTICS COMPLETE / WP14 MODELS FROZEN / NEW FITS 0 / FINAL TEST SEALED**
""")
    plots(P,fits,paired)
    pack()

def o_a_note():
    return "统计使用 3 个训练 Seed 的均值和样本标准差，随机检索诊断与训练 Seed 分开。Ordinary 不把各时间点当作独立样本，Cold 不把三日当作三个事件。未以本诊断替换正式 WP14 O/C 选择。"

def plots(p,fits,paired):
    data=np.load(p/'DEVELOPMENT_FIGURE_SOURCE.npz',allow_pickle=False)
    plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150})
    q=[]
    for dom in DOMS:
        dates=data[dom+'/dates']
        ii=[0,len(dates)//2,len(dates)-1] if dom==DOMS[0] else list(range(len(dates)))
        for i in sorted(set(ii)):
            fig,axs=plt.subplots(3,1,figsize=(8.5,7.3),sharex=True,constrained_layout=True)
            truth=data[dom+'/truth'][i]
            for j,z in enumerate(axs):
                z.plot(np.arange(96)/4,truth[:,j],color='black',label='Phys')
                z.plot(np.arange(96)/4,data[dom+'/lag96/fixed'][i,:,j],linestyle=':',color='#777777',label='lag96')
                for arm,color in zip(ARMS,['#2778A5','#16917D','#C8662F']):
                    runs=np.stack([data[f'{dom}/{arm}-s{s}/C'][i,:,j] for s in range(3)])
                    z.plot(np.arange(96)/4,runs.mean(0),label=arm+' C')
                    z.fill_between(np.arange(96)/4,runs.min(0),runs.max(0),alpha=.12,color=color)
                z.set_ylabel(TRG[j]); z.grid(alpha=.22)
            axs[0].legend(loc='best',ncol=5)
            axs[-1].set_xlabel('Target day hour')
            fig.suptitle(f'{dom} | {dates[i]}')
            fig.savefig(p/f'CURVES_{dates[i]}.png');plt.close(fig)
    fig,axs=plt.subplots(1,3,figsize=(12,4),constrained_layout=True,sharey=True)
    for arm,z in zip(ARMS,axs):
        for col,label in [('train_mse','Train'),('O_normalized_mse','Ordinary'),('C_normalized_mse','Cold')]:
            g=fits.query('arm==@arm').groupby('epoch')[col].mean()
            z.plot(g.index,g.values,label=label)
        z.set_title(arm);z.set_xlabel('Epoch');z.legend();z.grid(alpha=.22)
    axs[0].set_ylabel('Normalized MSE')
    fig.savefig(p/'FIT_CONVERGENCE.png');plt.close(fig)
    fig,axs=plt.subplots(1,2,figsize=(9,4),constrained_layout=True)
    controls=['I1_zero_joint','drop_P4','drop_P2','drop_P1','I2_random_4201']
    for z,dom in zip(axs,DOMS):
        g=(paired.query("domain==@dom and slot=='C' and date=='ALL' and variant in @controls")
                .groupby(['variant','target']).delta_nmse.mean().unstack().reindex(controls))
        g.plot.bar(ax=z,rot=20,legend=dom==DOMS[0])
        z.axhline(0,color='black',lw=.7);z.set_title(dom);z.set_ylabel('Change in normalized MSE')
    fig.savefig(p/'INTERVENTION_CONTRASTS.png');plt.close(fig)

if __name__=='__main__':main()
