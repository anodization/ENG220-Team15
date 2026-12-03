"""Reproducible cleaning and descriptive analysis for Cuba, NM. Run from any directory."""
from pathlib import Path
import json
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent
RAW=ROOT/'data'; CLEAN=ROOT/'output'; FIG=ROOT/'figures'
MONEY=['funded_to_date_usd',*[f'fy{y}_usd' for y in range(2026,2031)],'total_cost_usd','not_yet_funded_usd']
def clean_projects(df):
    df=df.copy(); df.columns=df.columns.str.strip()
    for c in MONEY:
        df[c]=pd.to_numeric(df[c].astype(str).str.replace(r'[$,\s]','',regex=True),errors='coerce')
    if df[MONEY].isna().any().any(): raise ValueError('Missing or invalid project amount; review original source')
    if (df[MONEY]<0).any().any(): raise ValueError('Negative project amount')
    if df.project_id.duplicated().any(): raise ValueError('Duplicate project ID')
    if not (df.total_cost_usd==df.funded_to_date_usd+df.not_yet_funded_usd).all(): raise ValueError('Project amounts do not reconcile')
    if not (df.not_yet_funded_usd==df[[f'fy{y}_usd' for y in range(2026,2031)]].sum(axis=1)).all(): raise ValueError('Annual requests do not reconcile')
    df['unfunded_pct']=100*df.not_yet_funded_usd/df.total_cost_usd.where(df.total_cost_usd>0)
    return df

# The app and analysis use the same files. Check the full schema before drawing anything.
REQUIRED_COLUMNS = {
    "projects": "project_id rank project sector funded_to_date_usd fy2026_usd fy2027_usd fy2028_usd fy2029_usd fy2030_usd total_cost_usd not_yet_funded_usd phased source_id".split(),
    "sources": "source_id agency title record_date url scope_note".split(),
    "barriers": "section target action responsible_agency program documented_status potential_benefit next_move source_ids".split(),
    "deficiencies": "entry_id code facility category finding survey_date notice_date current_status source_id".split(),
    "finance": "fiscal_year fund metric amount_usd source_id printed_page".split(),
    "assistance": "date action_code action source_id".split(),
    "observations": "date metric value unit meaning source_id".split(),
    "nm_comparison": "community entity_code project_id project sector funded_to_date_usd not_yet_funded_usd total_cost_usd printed_page source_id municipal_population_2020 population_source_id".split(),
    "funding_cases": "community state year project repayable_usd nonrepayable_usd reported_financing_usd funding_program result lesson source_id".split(),
    "priority_examples": "system system_id county population_served project requested_usd status score source_id".split(),
    "desalination": "record_id record_date program scope record_type amount_usd expended_usd last_quarter_expended_usd balance_usd projected_gpd reversion_date reported_phase reported_rating reported_status source_id".split(),
    "funding_paths": "project primary_path other_path what_to_verify source_ids".split(),
    "project_milestones": "project record_date documented_stage documented_funding agency_to_contact next_milestone permit_status contractor_or_bid assigned_owner target_date source_ids".split(),
    "model_inputs": "model parameter value unit provenance".split(),
}

def load_and_clean(data_dir=None):
    folder = Path(data_dir) if data_dir is not None else RAW
    tables = {}
    for name, columns in REQUIRED_COLUMNS.items():
        path = folder / (name + ".csv")
        if not path.is_file():
            raise ValueError(f"Missing research table: {name}.csv")
        frame = pd.read_csv(path, dtype={"project_id":str,"code":str})
        missing = set(columns) - set(frame.columns)
        if missing:
            raise ValueError(f"{name}.csv is missing required columns: {', '.join(sorted(missing))}")
        if frame.empty:
            raise ValueError(f"{name}.csv contains no research records")
        tables[name] = frame
    tables['projects']=clean_projects(tables['projects'])
    if tables['sources'].source_id.isna().any() or tables['sources'].source_id.duplicated().any(): raise ValueError('Missing or duplicate source ID')
    source_ids=set(tables['sources'].source_id)
    for name,t in tables.items():
        if 'source_id' in t and not set(t.source_id)<=source_ids: raise ValueError(f'Unrecognized source in {name}')
        if name!='sources':
            for c in t.select_dtypes('object'):
                t[c]=t[c].str.strip()
        for c in ['date','survey_date','notice_date']:
            if c in t:
                if name=='observations':
                    # Keep month-only source dates without inventing a day.
                    pd.to_datetime(t[c],format='mixed',errors='raise')
                else:
                    t[c]=pd.to_datetime(t[c],format='%Y-%m-%d',errors='raise')
    if tables['deficiencies'].entry_id.duplicated().any(): raise ValueError('Duplicate deficiency entry')
    f=tables['finance'].set_index('metric').amount_usd
    if f['Total operating revenues'] != f['Service charges'] + f['State operating grants'] or f['Total operating expenses'] != f['Other operating expenses'] + f['Depreciation'] or f['Operating income (loss)'] != f['Total operating revenues'] - f['Total operating expenses']: raise ValueError('FY2024 audit values do not reconcile')
    # Do not deduplicate repeated regulatory codes at distinct facilities or same-day actions.
    if tables['assistance'].duplicated().any(): raise ValueError('Duplicate assistance row: verify source before removing')
    for name,t in tables.items():
        if 'source_ids' in t and not all(set(s.split(';'))<=source_ids for s in t.source_ids):
            raise ValueError(f'Invalid source references in {name}')
    actions=tables['barriers']
    if list(actions.section)!=[1,3,4,2,5,6,15,16,9,7,8,10,11,12,13,14] or actions.target.nunique()!=5:
        raise ValueError('Proposal numbers or organization groups are inconsistent')
    if actions.isna().any().any():
        raise ValueError('Missing proposal details')
    j=tables['desalination'].set_index('record_id').loc['J2445']
    if j.expended_usd+j.balance_usd!=j.amount_usd or not 0<=j.last_quarter_expended_usd<=j.expended_usd:
        raise ValueError('J2445 amounts do not reconcile')
    if tables['desalination'].set_index('record_id').loc['SWS-2025',['expended_usd','balance_usd']].notna().any():
        raise ValueError('Do not treat a selection as an expenditure ledger')
    inputs=tables['model_inputs']
    if inputs[['model','parameter']].duplicated().any() or inputs.value.isna().any() or (inputs.value<0).any():
        raise ValueError('Invalid model assumptions')
    for name, parts, total in [('nm_comparison',['funded_to_date_usd','not_yet_funded_usd'],'total_cost_usd'),('funding_cases',['repayable_usd','nonrepayable_usd'],'reported_financing_usd')]:
        d=tables[name]
        if d[parts+[total]].isna().any().any() or (d[parts+[total]]<0).any().any() or not (d[parts].sum(axis=1)==d[total]).all():
            raise ValueError(f'Amounts do not reconcile in {name}')
    peers=tables['nm_comparison']
    if not set(peers.population_source_id)<=source_ids: raise ValueError('Unknown population source')
    if (peers.municipal_population_2020<=0).any() or (peers.groupby('community').municipal_population_2020.nunique()!=1).any(): raise ValueError('Inconsistent population denominator')
    if peers[['community','project_id']].duplicated().any(): raise ValueError('Duplicate comparison project')
    cuba=peers[peers.community=='Cuba'].set_index('project_id')
    core=tables['projects'].query("sector != 'Other'").set_index('project_id')
    cols=['funded_to_date_usd','not_yet_funded_usd','total_cost_usd']
    if not cuba[cols].sort_index().equals(core[cols].sort_index()): raise ValueError('Cuba comparison does not match capital plan')
    return tables

def run():
    CLEAN.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
    t=load_and_clean()
    for n,df in t.items(): df.to_csv(CLEAN/f'{n}.csv',index=False)
    w=t['projects'].query("sector != 'Other'").copy()
    total=int(w.total_cost_usd.sum()); gap=int(w.not_yet_funded_usd.sum()); funded=int(w.funded_to_date_usd.sum())
    summary={'water_and_wastewater_projects':len(w),'planned_total_usd':total,'funded_to_date_usd':funded,'not_yet_funded_usd':gap,'not_yet_funded_pct':gap/total*100,'notice_entries':len(t['deficiencies']),'assistance_entries':len(t['assistance']),'source_records':len(t['sources']),'barriers':len(t['barriers']),'usace_announced_local_share_usd':500000,'usace_announced_federal_share_usd':1500000}
    (CLEAN/'summary.json').write_text(json.dumps(summary,indent=2))
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'white'})
    def save(fig,name): fig.savefig(FIG/name,dpi=180,bbox_inches='tight');plt.close(fig)
    a=w.sort_values('total_cost_usd'); fig,ax=plt.subplots(figsize=(10,4.4)); ax.barh(a.project,a.funded_to_date_usd/1e6,label='Funded to date',color='#177E89');ax.barh(a.project,a.not_yet_funded_usd/1e6,left=a.funded_to_date_usd/1e6,label='Not yet funded',color='#D59A44');ax.set_xlabel('Millions of USD');ax.set_title('FY 2026–2030 ICIP | Historical planning snapshot',loc='left',fontweight='bold');ax.legend(loc='lower right');ax.grid(axis='x',alpha=.2);save(fig,'funding.png')
    fig,ax=plt.subplots(figsize=(8,3.6)); counts=t['deficiencies'].category.value_counts().sort_values();ax.barh(counts.index,counts.values,color='#177E89');ax.set_xlabel('Number of listed entries');ax.set_title('February 2025 notice | Deficiency categories',loc='left',fontweight='bold');ax.set_xticks(range(5));save(fig,'deficiencies.png')
    fig,ax=plt.subplots(figsize=(8,3.6)); years=t['assistance'].date.dt.year.value_counts().reindex(range(2021,2027),fill_value=0);ax.bar(years.index,years.values,color='#177E89');ax.set_ylabel('Recorded entries');ax.set_title('NMED assistance actions, 2021–2026',loc='left',fontweight='bold');ax.set_xticks(years.index);ax.set_xlabel('2026 is partial through Sep 14; zero means none listed in extract');save(fig,'assistance.png')
    f=t['finance'].set_index('metric').amount_usd
    fig,ax=plt.subplots(figsize=(8,3.6)); vals=[f['Total operating revenues']/1e6,f['Total operating expenses']/1e6]; bars=ax.bar(['Operating revenues','Operating expenses'],vals,color=['#177E89','#D59A44']);ax.bar_label(bars,labels=[f'${v:.3f}M' for v in vals],padding=4);ax.set_ylim(0,1.5);ax.set_ylabel('Millions of USD');ax.set_title('FY2024 water and sewer fund | Operating snapshot',loc='left',fontweight='bold');save(fig,'finance.png')
    peers=t['nm_comparison'].groupby('community')[['funded_to_date_usd','not_yet_funded_usd']].sum()
    fig,ax=plt.subplots(figsize=(8,4)); peers.div(1e6).plot.barh(stacked=True,ax=ax,color=['#177E89','#D59A44']);ax.set_xlabel('Millions of USD');ax.set_title('Water and wastewater plans: selected NM villages');ax.legend(['Funded to date','Not yet funded']);save(fig,'nm_comparison.png')
    cases=t['funding_cases'].set_index('community')[['repayable_usd','nonrepayable_usd']]
    fig,ax=plt.subplots(figsize=(9,4));cases.div(1e6).plot.barh(stacked=True,ax=ax,color=['#177E89','#D59A44']);ax.set_xlabel('Millions of USD');ax.set_title('Selected funding cases (reported financing)');ax.legend(['Repayable','Nonrepayable']);save(fig,'funding_cases.png')
    from models import export_models
    export_models(t, FIG)
    print(json.dumps(summary,indent=2));return summary
if __name__=='__main__': run()
