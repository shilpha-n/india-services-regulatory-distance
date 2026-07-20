#!/usr/bin/env python3
"""
India's regulatory distance to Australia and the UK in services.
Reproduces Stages 1-4 from the two raw OECD STRI CSVs (see RAW_* below).
Requires: duckdb, pandas, numpy, matplotlib, openpyxl.
Run: python3 stri_analysis.py [--datadir DIR] [--outdir DIR]
Vintage: 2025. Country set: 51 (HRV, HKG have no 2025 answers).
"""
import argparse, os
import duckdb, numpy as np, pandas as pd

RAW_POLICY = "OECD.TAD.TPD,DSD_STRI_POLICY@DF_STRI_POLICY_MAIN,+all.csv"
RAW_HETERO = "OECD.TAD.TPD,DSD_STRI@DF_STRI_HETERO,+all.csv"
SECTORS = ['J62_63','J61','K64','K65']
YEAR = '2025'
PA = {'1':'Restrictions on foreign entry','2':'Restrictions on movement of people',
      '3':'Other discriminatory measures','4':'Barriers to competition','5':'Regulatory transparency'}
# Policy-area mapping is a USER-VERIFIED external fact (confirmed 2026-07-07 against verbatim labels).

def norm(x):
    x = str(x).strip().lower()
    try: return format(float(x), '.10g')
    except ValueError: return x

def stage1(con):
    q = f"""SELECT ACTIVITY, METHODOLOGY, REF_AREA, COUNTERPART_AREA, CAST(OBS_VALUE AS DOUBLE) v
            FROM het WHERE TIME_PERIOD='{YEAR}' AND ACTIVITY IN {tuple(SECTORS)}"""
    df = con.execute(q).df(); rows = []
    for act in SECTORS:
        for meth in ('ANS','SCR'):
            s = df[(df.ACTIVITY==act)&(df.METHODOLOGY==meth)]
            pair = lambda a,b: s[(s.REF_AREA==a)&(s.COUNTERPART_AREA==b)].v.iloc[0]
            ind = s[s.REF_AREA=='IND'].sort_values('v').reset_index()
            rows.append(dict(sector=act, methodology=meth, IND_AUS=pair('IND','AUS'),
                IND_GBR=pair('IND','GBR'), benchA_IND_avg_all=s[s.REF_AREA=='IND'].v.mean(),
                benchA_n=(s.REF_AREA=='IND').sum(), benchB_AUS_GBR=pair('AUS','GBR'),
                rank_AUS=ind.query("COUNTERPART_AREA=='AUS'").index[0]+1,
                rank_GBR=ind.query("COUNTERPART_AREA=='GBR'").index[0]+1))
    return pd.DataFrame(rows)

def stage2(con):
    q = f"""SELECT REF_AREA c, ACTIVITY act, STRI_REGULATORY_MEASURE code,
            "STRI regulatory measure" AS label, OBS_VALUE v FROM pol
            WHERE MEASURE='ANS' AND TIME_PERIOD='{YEAR}' AND ACTIVITY IN {tuple(SECTORS)}"""
    df = con.execute(q).df()
    assert df.groupby('act')['c'].nunique().eq(51).all(), 'expect 51 countries per sector'
    df['vn'] = df.v.map(norm)
    df['is_memo'] = df.label.str.startswith('Memo:')
    attr = df.groupby(['act','code']).agg(memo=('is_memo','first'),
        all_yesno=('vn', lambda s: set(s) <= {'yes','no'})).reset_index()
    res, countries = [], sorted(df.c.unique())
    for act in SECTORS:
        sub = df[df.act==act].pivot(index='code', columns='c', values='vn')
        a = attr[attr.act==act].set_index('code').loc[sub.index]
        for name, mask in {'all': np.ones(len(sub),bool),
                           'binary_only': a.all_yesno.values, 'excl_memo': ~a.memo.values}.items():
            m = sub[mask]
            for x,y in [('IND','AUS'),('IND','GBR'),('AUS','GBR')]:
                res.append(dict(act=act, variant=name, pair=f'{x}-{y}', dist=(m[x]!=m[y]).mean(), n_meas=len(m)))
            res.append(dict(act=act, variant=name, pair='IND-avg50',
                dist=float(np.mean([(m['IND']!=m[c]).mean() for c in countries if c!='IND'])), n_meas=len(m)))
    return pd.DataFrame(res), df

def stage3(df):
    w = df.pivot_table(index=['act','code','label'], columns='c', values='vn', aggfunc='first').reset_index()
    w['policy_area'] = w.code.str.split('_').str[0].map(PA)
    w['is_memo'] = w.label.str.startswith('Memo:')
    out = []
    for pair,(a,b) in {'IND-AUS':('IND','AUS'),'IND-GBR':('IND','GBR')}.items():
        m = w[w[a]!=w[b]].copy(); m['pair'] = pair
        out.append(m[['pair','act','policy_area','code','label','is_memo','IND','AUS','GBR']])
    d = pd.concat(out).rename(columns={'act':'sector_code','IND':'answer_IND','AUS':'answer_AUS','GBR':'answer_GBR'})
    return d.sort_values(['sector_code','pair','code'])

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--datadir', default='.'); ap.add_argument('--outdir', default='.')
    args = ap.parse_args()
    con = duckdb.connect()
    for name, raw in [('pol',RAW_POLICY),('het',RAW_HETERO)]:
        path = os.path.join(args.datadir, raw).replace("'","''")
        con.execute(f"CREATE VIEW {name} AS SELECT * FROM read_csv_auto('{path}', all_varchar=true)")
    s1 = stage1(con);            s1.to_csv(os.path.join(args.outdir,'stage1_results.csv'), index=False)
    s2, ans = stage2(con);       s2.to_csv(os.path.join(args.outdir,'stage2_results.csv'), index=False)
    diff = stage3(ans);          diff.to_csv(os.path.join(args.outdir,'stage3_differing_measures.csv'), index=False)
    # Stage 2 vs Stage 1 comparison (ANS, all-measures)
    rows = []
    for _,r in s1[s1.methodology=='ANS'].iterrows():
        own = s2[(s2.act==r.sector)&(s2.variant=='all')].set_index('pair').dist
        for col,pr in [('IND_AUS','IND-AUS'),('IND_GBR','IND-GBR'),('benchB_AUS_GBR','AUS-GBR'),('benchA_IND_avg_all','IND-avg50')]:
            rows.append(dict(sector=r.sector, cell=pr, published_ANS=round(r[col],4),
                             own_all=round(own[pr],4), diff_pp=round((own[pr]-r[col])*100,1)))
    pd.DataFrame(rows).to_csv(os.path.join(args.outdir,'stage2_vs_stage1.csv'), index=False)
    print('done; outputs in', args.outdir)

if __name__ == '__main__':
    main()
