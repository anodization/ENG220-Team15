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
