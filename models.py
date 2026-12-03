"""Calculations for the four what-if models used in our presentation."""
import math
from pathlib import Path
import pandas as pd

def assumptions(table, model):
    """Read the named inputs from data/model_inputs.csv."""
    return table[table.model == model].set_index("parameter").value.to_dict()

def nonnegative(value):
    if not math.isfinite(value) or value < 0:
        raise ValueError("Use a finite, nonnegative value.")
    return value

def fraction(percent):
    if not math.isfinite(percent) or not 0 <= percent <= 100:
        raise ValueError("Percentage must be between 0 and 100.")
    return percent / 100

def staffing(wage, hourly_rate, hours):
    nonnegative(wage); nonnegative(hourly_rate); nonnegative(hours)
    if hourly_rate == 0:
        raise ValueError("Hourly rate must be greater than zero.")
    return {"dedicated": wage, "shared": hourly_rate * hours,
            "break_even_hours": wage / hourly_rate}

def local_match(cost, federal_pct, aid=0):
    nonnegative(cost); nonnegative(aid)
    federal = cost * fraction(federal_pct)
    return match_balance(cost - federal, aid) | {"federal": federal}

def match_balance(local, aid):
    nonnegative(local); nonnegative(aid)
    applied = min(aid, local)
    return {"local": local, "aid_applied": applied, "remaining": local - applied}

def financing(cost, nonrepayable_pct, annual_rate, years):
    nonnegative(cost); nonnegative(annual_rate)
    if years < 1 or int(years) != years:
        raise ValueError("Loan term must be a positive whole number of years.")
    subsidy = cost * fraction(nonrepayable_pct)
    principal = cost - subsidy
    r = annual_rate / 100
    payment = principal / years if r == 0 else principal * r / (-math.expm1(-years * math.log1p(r)))
    return {"nonrepayable": subsidy, "principal": principal,
            "annual_payment": payment, "total_repaid": payment * years}

def waterline_scenarios(cost, forgiveness_pct=90, grant_pct=75):
    return pd.DataFrame([
        {"scenario": label, **financing(cost, pct, 0, 1)}
        for label, pct in [("100% loan", 0), (f"{forgiveness_pct:g}% forgiveness", forgiveness_pct),
                           (f"{grant_pct:g}% grant", grant_pct)]
    ])[["scenario", "principal", "nonrepayable"]]

def planning_grant(cost, max_pct=75, cap=60000):
    nonnegative(cost); nonnegative(cap)
    grant = min(cost * fraction(max_pct), cap)
    return {"grant": grant, "applicant": cost - grant}

def export_models(tables, directory):
    """Create static charts with the same defaults used in Streamlit."""
    import matplotlib.pyplot as plt
    from matplotlib.ticker import StrMethodFormatter
    out = Path(directory)
    out.mkdir(parents=True, exist_ok=True)
    teal, gold = "#177E89", "#D59A44"
    inputs = tables["model_inputs"]
    def save(fig, ax, name, xlabel, ylabel):
        ax.set(xlabel=xlabel, ylabel=ylabel)
        ax.grid(alpha=.2)
        fig.tight_layout()
        fig.savefig(out / name, dpi=180, bbox_inches="tight")
        plt.close(fig)
    s = assumptions(inputs, "staffing")
    wage, rate = s["annual_wage"], s["hourly_rate"]
    h = list(range(0, 1401, 10))
    fig, ax = plt.subplots(figsize=(8,4.5))
    ax.plot(h, [wage]*len(h), label="Dedicated wage", color=gold)
    ax.plot(h, [rate*i for i in h], label="Shared service", color=teal)
    ax.scatter([wage/rate], [wage], color=teal)
    ax.annotate(f"{wage/rate:.0f} hours/year", (wage/rate,wage), xytext=(8,8), textcoords="offset points")
    ax.set_title("Illustrative staffing costs (wages only)")
    ax.legend()
    ax.yaxis.set_major_formatter(StrMethodFormatter("${x:,.0f}"))
    save(fig,ax,"staffing_model.png","Annual hours","Annual cost")
    m = assumptions(inputs, "match")
    result = match_balance(m["initial_local"], m["state_assistance"])
    fig, ax = plt.subplots(figsize=(8,3))
    ax.barh(["Initial local share"],[result["aid_applied"]],color=teal,label="Hypothetical state help")
    ax.barh(["Initial local share"],[result["remaining"]],left=[result["aid_applied"]],color=gold,label="Remaining")
    ax.set_title("La Loma initial-increment scenario (unverified)")
    ax.xaxis.set_major_formatter(StrMethodFormatter("${x:,.0f}"))
    ax.legend(loc="upper center",bbox_to_anchor=(.5,-.3),ncol=2)
    save(fig,ax,"match_model.png","Dollars","")
    w = assumptions(inputs,"waterline")
    scenarios = waterline_scenarios(w["total_cost"],w["forgiveness_pct"],w["grant_pct"])
    fig,ax=plt.subplots(figsize=(9,4))
    ax.barh(scenarios.scenario,scenarios.principal/1e6,label="Repayable principal",color=gold)
    ax.barh(scenarios.scenario,scenarios.nonrepayable/1e6,left=scenarios.principal/1e6,label="Grant / forgiven principal",color=teal)
    ax.invert_yaxis(); ax.legend(loc="upper center",bbox_to_anchor=(.5,-.25),ncol=2)
    ax.set_title("Highway 550: hypothetical financing")
    save(fig,ax,"waterline_model.png","Millions of dollars","")
    p = assumptions(inputs,"planning")
    x=list(range(0,160001,1000))
    y=[planning_grant(c,p["max_pct"],p["max_grant"])["grant"] for c in x]
    fig,ax=plt.subplots(figsize=(8,4))
    ax.plot(x,y,color=teal); ax.scatter([p["eligible_cost"]],[planning_grant(p["eligible_cost"],p["max_pct"],p["max_grant"])["grant"]],color=gold)
    ax.set_title("USDA PPG: potential grant ceiling")
    ax.xaxis.set_major_formatter(StrMethodFormatter("${x:,.0f}"))
    ax.yaxis.set_major_formatter(StrMethodFormatter("${x:,.0f}"))
    save(fig,ax,"planning_model.png","Eligible planning cost","Maximum potential grant")
    j=tables["desalination"].set_index("record_id").loc["J2445"]
    fig,ax=plt.subplots(figsize=(8,3))
    ax.barh(["J2445"],[j.expended_usd/1e6],label="Expended",color=teal)
    ax.barh(["J2445"],[j.balance_usd/1e6],left=[j.expended_usd/1e6],label="Balance",color=gold)
    ax.legend(); ax.set_title("J2445 appropriation as of June 2026")
    save(fig,ax,"desalination_balance.png","Millions of dollars","")
