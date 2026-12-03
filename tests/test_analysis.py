import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from analysis import load_and_clean,clean_projects
import pytest

def test_totals():
    t=load_and_clean(); w=t['projects'].query("sector != 'Other'")
    assert w.total_cost_usd.sum()==14479000
    assert w.not_yet_funded_usd.sum()==10261000
    assert w.funded_to_date_usd.sum()==4218000
    assert len(t['deficiencies'])==12
    assert len(t['assistance'])==33
    assert len(t['barriers'])==16

def test_invalid_amount():
    p=load_and_clean()['projects'];p.loc[0,'total_cost_usd']=1
    with pytest.raises(ValueError):clean_projects(p)

def test_missing_amount():
    p=load_and_clean()['projects'];p.loc[0,'total_cost_usd']=float('nan')
    with pytest.raises(ValueError):clean_projects(p)

def test_comparisons_and_sources():
    t=load_and_clean()
    assert t['sources'].source_id.is_unique
    assert set(f'P{i:02d}' for i in range(1,17)) <= set(t['sources'].source_id)
    p=t['nm_comparison'].groupby('community').not_yet_funded_usd.sum()
    assert p.to_dict()=={'Cuba':10261000,'Reserve':2100000,'San Ysidro':2069800}
    c=t['funding_cases']
    assert (c.repayable_usd+c.nonrepayable_usd==c.reported_financing_usd).all()
    assert len(t['priority_examples'])==5

def test_proposal_groups_and_funding_records():
    t=load_and_clean()
    assert list(t['barriers'].section)==[1,3,4,2,5,6,15,16,9,7,8,10,11,12,13,14]
    assert t['barriers'].target.nunique()==5
    j=t['desalination'].set_index('record_id').loc['J2445']
    assert j.amount_usd==1500000
    assert j.expended_usd==1128779
    assert j.balance_usd==371221
    assert len(t['funding_paths'])==5
    assert len(t['project_milestones'])==6

def test_models():
    from models import staffing,local_match,match_balance,financing,planning_grant
    assert staffing(47500,65,500)['break_even_hours']==pytest.approx(730.76923)
    assert local_match(2000000,75)['local']==500000
    assert match_balance(470469,250000)['remaining']==220469
    assert match_balance(100,200)['remaining']==0
    assert financing(4800000,90,0,20)['principal']==480000
    assert financing(4800000,75,0,20)['annual_payment']==60000
    assert financing(1000,0,5,1)['annual_payment']==pytest.approx(1050)
    assert planning_grant(80000)=={'grant':60000,'applicant':20000}
    assert planning_grant(120000)=={'grant':60000,'applicant':60000}
    with pytest.raises(ValueError): staffing(47500,0,500)
    with pytest.raises(ValueError): financing(100,101,0,20)

def test_loader_reads_changed_files(tmp_path):
    import shutil
    from pathlib import Path
    from analysis import RAW
    shutil.copytree(RAW,tmp_path/"data")
    folder=tmp_path/"data"
    before=load_and_clean(folder)
    path=folder/"barriers.csv"
    text=path.read_text(encoding="utf-8")
    path.write_text(text.replace("Improve Water Project Fund ranking","Updated test title"),encoding="utf-8")
    after=load_and_clean(folder)
    assert before["barriers"].iloc[0].action != after["barriers"].iloc[0].action

def test_missing_and_old_schema(tmp_path):
    import shutil
    from analysis import RAW
    folder=tmp_path/"data"
    shutil.copytree(RAW,folder)
    path=folder/"desalination.csv"
    path.unlink()
    with pytest.raises(ValueError,match="Missing research table: desalination"):
        load_and_clean(folder)
    shutil.copy(RAW/"desalination.csv",path)
    path=folder/"barriers.csv"
    path.write_text(path.read_text(encoding="utf-8").replace("section,target,","section,old_target,",1),encoding="utf-8")
    with pytest.raises(ValueError,match="missing required columns: target"):
        load_and_clean(folder)
