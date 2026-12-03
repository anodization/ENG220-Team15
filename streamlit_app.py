"""Public research dashboard for ENG 220 Team 15."""
import logging
import pandas as pd
import plotly.express as px
import streamlit as st
from analysis import load_and_clean
from models import assumptions, staffing, local_match, match_balance, financing, waterline_scenarios, planning_grant

TEAL = "#177E89"
GOLD = "#D59A44"
PAGES = ["Project overview", "Capital projects", "System deficiencies",
         "Agency assistance", "Utility finances", "Community comparisons",
         "Funding and policy", "Financial models", "Project milestones", "Research sources"]

def data():
    # These small CSVs are cheap to reload. Do not cache a snapshot across
    # deployments: changing a CSV or its columns must take effect on rerun.
    return load_and_clean()

def chart(fig, key):
    fig.update_layout(margin=dict(l=10,r=15,t=45,b=10), legend_title_text="",
                      font=dict(size=14), paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True, key=key)

def table(df, name):
    st.dataframe(df, hide_index=True, use_container_width=True)
    st.download_button("Download CSV", df.to_csv(index=False),
                       file_name=name+".csv", mime="text/csv", key="download_"+name)

def refs(t, *ids):
    with st.expander("Sources and original records", expanded=True):
        sources = t["sources"].set_index("source_id")
        for sid in dict.fromkeys(ids):
            r = sources.loc[sid]
            st.markdown(f"**{r.agency} — [{r.title}]({r.url})** ({r.record_date})")
            st.caption(r.scope_note)

def funding_chart(df, key, y="project"):
    if df.empty:
        st.info("Select at least one category to see the funding chart.")
        return
    names={"funded_to_date_usd":"Funded to date","not_yet_funded_usd":"Not yet funded"}
    long=df.rename(columns=names)
    fig=px.bar(long,x=list(names.values()),y=y,orientation="h",
               color_discrete_sequence=[TEAL,GOLD],labels={"value":"US dollars",y:""})
    fig.update_layout(barmode="stack",yaxis=dict(autorange="reversed"))
    fig.update_xaxes(tickprefix="$",tickformat="~s")
    chart(fig,key)

def roadmap():
    for title,owners,description in [
        ("Days 1–30: Reconcile records","Village, NMFA, NMED and USACE","Collect application and score histories, active awards, current match obligations, violations and La Loma status."),
        ("Days 31–60: Close design gaps","Village, engineers and DFA","Update scopes, cost estimates, preliminary engineering reports, permits, ICIP priorities and funding paths."),
        ("Days 61–90: Apply and assign responsibility","Village and program agencies","Seek written eligibility decisions, submit applications that are ready, and set an accountable owner and dated milestone for each project.")
    ]:
        st.markdown(f"**{title}** — {owners}")
        st.write(description)

def desalination_section(t):
    st.header("Desalination: separate design and construction records")
    d=t["desalination"].set_index("record_id")
    s,j=d.loc["SWS-2025"],d.loc["J2445"]
    a,b,c=st.columns(3)
    a.metric("2025 design selection",f"${s.amount_usd:,.0f}")
    b.metric("J2445 appropriation",f"${j.amount_usd:,.0f}")
    c.metric("Estimated design output",f"{s.projected_gpd:,.0f} gal/day")
    st.write("NMED and the Office of the State Engineer selected Cuba for desalination design through the 2025 Strategic Water Supply program. The projected daily production is not an operating measurement. LFC separately reports a state construction appropriation. The records cover different purposes and are not interchangeable cash balances.")
    st.subheader("J2445 appropriation — as of June 2026")
    amounts=pd.DataFrame({"Appropriation":["J2445"],"Expended":[j.expended_usd],"Remaining":[j.balance_usd]})
    fig=px.bar(amounts,x=["Expended","Remaining"],y="Appropriation",orientation="h",color_discrete_sequence=[TEAL,GOLD],labels={"value":"US dollars","variable":"Financial status"})
    fig.update_xaxes(tickprefix="$",tickformat="~s")
    chart(fig,"j2445_balance")
    a,b,c=st.columns(3)
    a.metric("Expended",f"${j.expended_usd:,.0f}")
    b.metric("Remaining balance",f"${j.balance_usd:,.0f}")
    c.metric("Expended in last quarter",f"${j.last_quarter_expended_usd:,.0f}")
    st.write(f"The report shows {j.expended_usd/j.amount_usd:.1%} of the appropriation expended, a green progress rating and phase Other. It also states that no substantive progress was reported in the last quarter. The reversion date is {j.reversion_date}. These are financial and reporting records, not a percentage of construction complete or proof that water is being produced.")
    st.write("Our proposal is to reconcile the design selection and construction appropriation with their actual signed agreements and milestones before requesting funding for a separate missing phase.")
    table(t["desalination"],"desalination")
    refs(t,"SWS2025","LFC26Q4")

def funding_paths(t,key):
    st.subheader("Which funding program fits each project?")
    st.write("This matrix gives Cuba a starting point for agency conversations. Each phase must be screened for eligibility, existing commitments and scope. Drinking-water financing and wastewater financing are separate programs.")
    p=t["funding_paths"]
    table(p,key)
    refs(t,"ICIP","USACE","LALOMA_EA","DWSRF","CWSRF","P13","WPF","SWS2025","LFC26Q4")

def financial_models(t):
    st.header("Financial models from our presentation")
    st.write("These calculations show how different funding or staffing assumptions change costs. The models are useful for asking better questions about real offers; none is an approved grant, quote, or loan. Default inputs come from the presentation or the original sources described in the assumptions table.")
    inputs=t["model_inputs"]
    selected=st.radio("Choose a model",["Shared operator costs","La Loma matching funds","Waterline financing","USDA planning grant"],horizontal=True)
    if selected=="Shared operator costs":
        s=assumptions(inputs,"staffing")
        st.subheader("Shared certified operator versus dedicated wage")
        st.write("A small water system may need trained staff but not be able to carry every staffing cost alone. Slide 15 compares a dedicated annual wage of $47,500 with an assumed shared-service rate of $65 per hour. The crossover is a cost illustration, not a staffing recommendation.")
        a,b=st.columns(2)
        wage=a.number_input("Dedicated annual wage (USD)",min_value=0.0,max_value=1000000.0,value=float(s["annual_wage"]),step=500.0)
        rate=b.number_input("Shared service rate (USD/hour)",min_value=1.0,max_value=1000.0,value=float(s["hourly_rate"]),step=5.0)
        hours=st.slider("Required coverage hours per year",0,8760,500,10)
        v=staffing(wage,rate,hours)
        a,b,c=st.columns(3)
        a.metric("Dedicated wage",f"${v['dedicated']:,.0f}")
        b.metric("Shared coverage",f"${v['shared']:,.0f}")
        c.metric("Cost crossover",f"{v['break_even_hours']:,.1f} h/year")
        end=max(1400,hours,min(8760,v["break_even_hours"]*1.15))
        x=sorted(set([i*end/100 for i in range(101)]+[hours]+([v["break_even_hours"]] if v["break_even_hours"]<=end else [])))
        df=pd.DataFrame({"Annual hours":x,"Dedicated wage":[wage]*len(x),"Shared service":[rate*i for i in x]})
        fig=px.line(df,x="Annual hours",y=["Dedicated wage","Shared service"],color_discrete_sequence=[GOLD,TEAL],labels={"value":"Annual cost (USD)","variable":"Staffing option"})
        if v["break_even_hours"]<=end:
            fig.add_vline(x=v["break_even_hours"],line_dash="dash")
        chart(fig,"staffing_model")
        st.latex(r"h_{break-even}=W/r")
        st.caption("W is annual wage and r is hourly shared-service rate. Benefits, travel, emergency response, certification coverage and other costs are excluded. If the crossover exceeds 8,760 hours, it is outside a single year's available clock hours. Equal dollar costs do not establish equivalent service.")
        table(df,"staffing_scenario")
        refs(t,"P10","P11","NOV")
    elif selected=="La Loma matching funds":
        m=assumptions(inputs,"match")
        st.subheader("Federal and local cost share")
        st.write("USACE announced an approximate $2 million La Loma project with a 75% federal and 25% local cost share. The presentation also tests an initial-increment local share of $470,469 and a hypothetical $250,000 state contribution. Only the split and approximate announced scope are confirmed here; the exact increment needs the signed agreement.")
        mode=st.radio("Scenario",["Announced approximate budget","Presentation initial-increment model"],key="match_mode")
        if mode=="Announced approximate budget":
            cost=st.number_input("Project cost (USD)",min_value=0.0,value=float(m["announced_budget"]),step=10000.0)
            federal=st.slider("Federal share (%)",0,100,int(m["federal_pct"]))
            aid=st.number_input("Hypothetical eligible state assistance (USD)",min_value=0.0,value=0.0,step=10000.0,key="announced_aid")
            v=local_match(cost,federal,aid)
            st.metric("Federal share",f"${v['federal']:,.0f}")
        else:
            local=st.number_input("Unverified initial local share (USD)",min_value=0.0,value=float(m["initial_local"]),step=1000.0)
            aid=st.number_input("Hypothetical eligible state assistance (USD)",min_value=0.0,value=float(m["state_assistance"]),step=10000.0,key="initial_aid")
            v=match_balance(local,aid)
        a,b,c=st.columns(3)
        a.metric("Local share before assistance",f"${v['local']:,.0f}")
        b.metric("Hypothetical assistance applied",f"${v['aid_applied']:,.0f}")
        c.metric("Remaining local share",f"${v['remaining']:,.0f}")
        df=pd.DataFrame({"Scenario":["Local portion"],"Hypothetical state assistance":[v["aid_applied"]],"Remaining local portion":[v["remaining"]]})
        chart(px.bar(df,x=["Hypothetical state assistance","Remaining local portion"],y="Scenario",orientation="h",color_discrete_sequence=[TEAL,GOLD],labels={"value":"US dollars","variable":"Local share"}),"match_model")
        st.caption("Assistance is capped at the local share in this calculation. DFA must confirm whether the agreement and match are eligible; no state contribution is assumed to have been awarded.")
        table(pd.DataFrame([v]),"match_scenario")
        refs(t,"USACE","P09","LALOMA_EA")
    elif selected=="Waterline financing":
        w=assumptions(inputs,"waterline")
        st.subheader("What would Cuba have to repay?")
        st.write("The Highway 550 waterline is listed at $4.8 million total cost and $4.7 million not yet funded in the ICIP. Slide 19 models three possible financing arrangements for the full cost. The forgiveness and grant percentages are examples, not offers.")
        basis=st.radio("Cost basis",["Total ICIP estimate","ICIP listed gap","Custom cost"])
        cost=float(w["total_cost"] if basis=="Total ICIP estimate" else w["unfunded_cost"]) if basis!="Custom cost" else st.number_input("Custom eligible cost (USD)",min_value=0.0,value=float(w["total_cost"]),step=10000.0)
        df=waterline_scenarios(cost,w["forgiveness_pct"],w["grant_pct"])
        display=df.rename(columns={"principal":"Repayable principal","nonrepayable":"Grant or forgiven principal"})
        chart(px.bar(display,x=["Repayable principal","Grant or forgiven principal"],y="scenario",orientation="h",color_discrete_sequence=[GOLD,TEAL],labels={"value":"US dollars","variable":"Financing","scenario":""}),"waterline_model")
        table(df,"waterline_comparison")
        st.subheader("Try a loan repayment scenario")
        pct=st.slider("Nonrepayable portion (%)",0,100,int(w["grant_pct"]))
        a,b=st.columns(2)
        rate=a.number_input("Annual interest rate (%)",min_value=0.0,max_value=25.0,value=0.0,step=.25)
        years=b.number_input("Repayment period (years)",min_value=1,max_value=50,value=20)
        v=financing(cost,pct,rate,years)
        a,b,c=st.columns(3)
        a.metric("Repayable principal",f"${v['principal']:,.0f}")
        b.metric("Annual payment",f"${v['annual_payment']:,.0f}")
        c.metric("Total repaid",f"${v['total_repaid']:,.0f}")
        st.write("The payment calculation assumes equal annual payments and a fixed rate with no fees. At zero interest, the annual payment is principal divided by years. Actual loan schedules, project eligibility, affordability and existing commitments must be checked with the agency.")
        table(pd.DataFrame([{"cost_usd":cost,"nonrepayable_pct":pct,"annual_rate_pct":rate,"years":years,**v}]),"waterline_repayment")
        refs(t,"ICIP","P06","P13","FY24")
    else:
        p=assumptions(inputs,"planning")
        st.subheader("USDA predevelopment planning grant")
        st.write("USDA's planning grant can pay up to 75% of eligible planning costs, with a $60,000 maximum. Slide 20 uses an $80,000 study to show where the cap is reached. Eligibility, eligible costs and actual awards are decided by USDA.")
        cost=st.number_input("Eligible planning cost (USD)",min_value=0.0,value=float(p["eligible_cost"]),step=5000.0)
        v=planning_grant(cost,p["max_pct"],p["max_grant"])
        a,b=st.columns(2)
        a.metric("Maximum potential grant",f"${v['grant']:,.0f}")
        b.metric("Applicant portion",f"${v['applicant']:,.0f}")
        end=max(160000,cost)
        x=sorted(set([i*end/100 for i in range(101)]+[cost,80000]))
        df=pd.DataFrame({"Eligible cost (USD)":x,"Maximum potential grant (USD)":[planning_grant(c,p["max_pct"],p["max_grant"])["grant"] for c in x]})
        fig=px.line(df,x="Eligible cost (USD)",y="Maximum potential grant (USD)",color_discrete_sequence=[TEAL])
        fig.add_scatter(x=[cost],y=[v["grant"]],mode="markers",name="Selected cost",marker=dict(color=GOLD,size=11))
        chart(fig,"planning_model")
        st.latex(r"G=\min(0.75C,60000)")
        st.caption("This is the maximum under the stated program rules, not a promised grant. The Village could also ask NMFA about TAP as a separate planning option.")
        table(pd.DataFrame([{"eligible_cost_usd":cost,**v}]),"planning_scenario")
        refs(t,"P14","P02")
    with st.expander("Model inputs and provenance"):
        table(inputs,"presentation_assumptions")

def main():
    st.set_page_config(page_title="Cuba Water Research | Team 15",layout="wide",initial_sidebar_state="expanded")
    st.markdown("""<style>
    section[data-testid="stSidebar"] {min-width: 280px;}
    section[data-testid="stSidebar"] div.stButton button {justify-content:flex-start; text-align:left; min-height:43px; border-radius:7px; font-weight:550;}
    .block-container {padding-top:2.4rem; max-width:1350px;}
    </style>""", unsafe_allow_html=True)
    if st.session_state.get("water_page") not in PAGES:
        st.session_state.water_page=PAGES[0]
    with st.sidebar:
        st.header("Explore our research")
        st.caption("ENG 220 • Team 15")
        for label in PAGES:
            if st.button(label,key="nav_"+label,use_container_width=True,
                         type="primary" if st.session_state.water_page==label else "secondary"):
                st.session_state.water_page=label
                st.rerun()
        st.divider()
        st.markdown("[GitHub repository](https://github.com/anodization/ENG220-Team15)")
        st.caption("University of New Mexico")
    page=st.session_state.water_page
    st.title("Water Infrastructure in Cuba, New Mexico")
    st.caption("Understanding the funding, engineering and policy challenges facing rural water systems • UNM ENG 220")
    try:
        t=data()
    except (OSError, ValueError, KeyError, AttributeError):
        logging.getLogger(__name__).exception("Research data failed validation")
        st.error("The research data could not be loaded. Please refresh the page. If the problem continues, contact the project team.")
        st.stop()
    w=t["projects"].query("sector != 'Other'")
    total=w.total_cost_usd.sum()
    gap=w.not_yet_funded_usd.sum()
    if page=="Project overview":
        st.header("Project abstract")
        st.write("Our project focuses on the Village of Cuba, New Mexico, and the challenges it faces in improving its water and wastewater systems. We wanted to understand why important projects can be difficult to fund and complete, even when there are government programs designed to help rural communities. We studied the Village's capital plan, state water-system records, utility finances and funding programs. We also looked at how other small communities have dealt with similar problems.")
        st.subheader("What we found")
        a,b,c=st.columns(3)
        a.metric("Planned water and sewer projects",f"${total/1e6:.3f}M")
        b.metric("Listed as not yet funded",f"${gap/1e6:.3f}M")
        c.metric("Share not yet funded",f"{gap/total:.1%}")
        st.write("The capital plan shows a large gap between the cost of the projects and the money listed as funded. A 2025 state notice also describes problems with water equipment, maintenance, staffing and management. The FY2024 financial report shows that the utility's operating expenses were greater than its operating revenues. Together, these records show why paying for construction alone is not enough: the Village also needs the people and resources to operate and maintain the system.")
        st.subheader("Desalination: funding already identified")
        d=t["desalination"].set_index("record_id")
        a,b=st.columns(2)
        a.metric("2025 SWS design selection",f"${d.loc['SWS-2025','amount_usd']/1e6:.1f}M")
        b.metric("Separate J2445 appropriation",f"${d.loc['J2445','amount_usd']/1e6:.1f}M")
        st.write("These are separate records for desalination design and construction. The selection is not proof of payment or a finished facility. Neither amount is subtracted from the four-project ICIP funding gap. See Capital projects for the dated expenditure record.")
        st.subheader("Our coalition proposal")
        st.write("We propose that Cuba receive support for the projects that are most important to the Village. A coalition of community members, engineers, water operators, funding specialists, attorneys and policymakers could help prepare designs and grant applications, build funding requests backed by evidence, and advocate for policies that make it easier for rural communities to improve their infrastructure. The Village would remain responsible for its decisions.")
        st.subheader("How this can help other rural communities")
        st.write("Our approach is to identify the local problem, gather reliable records, find the funding programs that fit it, and keep track of the project through construction. Other communities can use the same approach even if their infrastructure needs are different. Our comparison page shows examples of both unmet needs and successful financing.")
        st.info("This research uses dated public records. The capital plan is not a current award ledger, and past deficiencies do not establish current drinking-water safety. This is a student research project, not an official Village website.")
        st.subheader("Funding shown in Cuba's capital plan")
        funding_chart(w,"overview_funding")
        st.subheader("Our proposed 90-day plan")
        roadmap()
        st.write("The Funding and policy page explains all 16 actions by the organizations they target. The Project milestones page connects each project to a proposed next step. The Financial models page lets readers reproduce the presentation's what-if calculations.")
        refs(t,"ICIP","NOV","FY24","NMPEER","SWS2025","LFC26Q4","P15","P16")
    elif page=="Capital projects":
        st.header("What needs to be built or replaced?")
        st.write("New Mexico's Infrastructure Capital Improvement Plan (ICIP) is a five-year list of the projects that communities want to complete. The Village's FY2026–2030 plan includes four water and wastewater projects and two park projects. The graph separates the money listed as funded from the amount the plan still requests. It is not a list of actual expenditures.")
        sectors=st.multiselect("Choose project categories",list(t["projects"].sector.unique()),default=["Drinking water","Wastewater"])
        d=t["projects"][t["projects"].sector.isin(sectors)]
        a,b,c=st.columns(3)
        a.metric("Selected planned cost",f"${d.total_cost_usd.sum():,.0f}")
        b.metric("Listed as funded",f"${d.funded_to_date_usd.sum():,.0f}")
        c.metric("Listed as not yet funded",f"${d.not_yet_funded_usd.sum():,.0f}")
        funding_chart(d,"capital")
        st.write("The waterline and La Loma tank are the largest water projects in this plan. Replacing old lines can help address leaks and distribution problems; reliable storage can help meet demand and maintain pressure. The meter project can improve measurement and billing, and sewer improvements help the Village manage wastewater.")
        st.subheader("What we propose")
        st.write("The coalition could help Cuba identify which project phases are ready to apply for funding, get engineering assistance for the remaining work, and match each project with eligible state or federal programs. A separate USACE announcement describes La Loma's planned federal and local cost share; we do not add that announcement to the ICIP because the scopes may overlap.")
        table(d,"capital_projects")
        st.subheader("La Loma: why the dates of these records matter")
        st.write("The April 2025 USACE announcement described a planned 450,000-gallon tank. A January 2026 draft environmental assessment describes a proposed 470,000-gallon replacement. It also reports that the existing system serves around 1,500 year-round residents, which is different from the population living inside the Village boundaries. The assessment explains the need for replacement and the condition of the old tank at the time of the report. Neither document proves the new tank has been completed.")
        table(t["observations"][t["observations"].source_id=="LALOMA_EA"],"la_loma_assessment")
        refs(t,"ICIP","USACE","LALOMA_EA","P07","P08")
        st.divider()
        desalination_section(t)
        st.divider()
        funding_paths(t,"capital_paths")
    elif page=="System deficiencies":
        st.header("Problems identified in the water system")
        st.write("The New Mexico Environment Department (NMED) inspects public water systems. A February 2025 notice lists 12 deficiencies following an August 2024 sanitary survey. We grouped those entries by the part of the system involved, rather than counting them as separate current violations.")
        cats=st.multiselect("Choose categories",list(t["deficiencies"].category.unique()),default=list(t["deficiencies"].category.unique()))
        d=t["deficiencies"][t["deficiencies"].category.isin(cats)]
        counts=d.groupby("category").size().rename("entries").reset_index().sort_values("entries")
        if d.empty:
            st.info("No deficiency entries match the selected categories.")
        fig=px.bar(counts,x="entries",y="category",orientation="h",text="entries",color_discrete_sequence=[TEAL],labels={"entries":"Notice entries","category":""})
        fig.update_xaxes(dtick=1)
        chart(fig,"deficiencies")
        st.write("Several findings concern the wells, while others involve treatment equipment, maintenance, storage and distribution. The notice also describes operator certification and management issues. This matters because new equipment does not replace the need for trained operators and regular inspections.")
        st.subheader("What we propose")
        st.write("The Village could use engineering and operator assistance to address equipment and staffing needs together. The coalition could help document the corrective work and connect the Village with technical assistance. A local pressure reading of 20 psi in the 2024 survey is evidence of a historical problem, not the pressure throughout the Village today.")
        table(d,"deficiencies")
        refs(t,"NOV","SURVEY","P02","P10","P11")
    elif page=="Agency assistance":
        st.header("What help has the water system received?")
        st.write("Drinking Water Watch records actions taken by or with the state drinking-water program. We collected 33 entries from 2021 through September 14, 2026. These include responses to assistance requests, technical help, funding assistance, engineering reviews and environmental assessments.")
        a=t["assistance"].copy()
        a["year"]=a.date.dt.year
        yr=st.slider("Year range",2021,2026,(2021,2026))
        actions=st.multiselect("Action types",sorted(a.action.unique()),default=sorted(a.action.unique()))
        d=a[a.year.between(*yr)&a.action.isin(actions)]
        if d.empty:
            st.info("No assistance records match these filters.")
        groups=d.groupby(["year","action"]).size().rename("entries").reset_index()
        fig=px.bar(groups,x="year",y="entries",color="action",labels={"entries":"Recorded actions","year":"Year","action":"Action"})
        fig.update_xaxes(dtick=1,range=[yr[0]-.5,yr[1]+.5])
        chart(fig,"assistance")
        st.caption("2026 is a partial year. A blank year means no actions were listed in this extract, not that no assistance occurred.")
        st.write("The records show that Cuba has received some forms of help. A Drinking Water Watch action coded TAP does not establish an NMFA Technical Assistance Program award. These records do not say how much money was awarded or whether individual repairs were completed. Our proposal is to connect the right assistance with specific Village priorities.")
        table(d,"assistance")
        refs(t,"DWW","P02","P15","P16")
    elif page=="Utility finances":
        st.header("Can the utility afford to operate and take on new debt?")
        st.write("The FY2024 financial audit reports revenues, expenses and cash flow for the Village's Water and Sewer Fund #500. We use those figures to examine the utility's ability to support ongoing operations. These are not the same as the capital project costs.")
        f=t["finance"].set_index("metric").amount_usd
        a,b,c=st.columns(3)
        a.metric("Operating revenues",f"${f['Total operating revenues']:,.0f}")
        b.metric("Operating expenses",f"${f['Total operating expenses']:,.0f}")
        c.metric("Operating loss",f"${-f['Operating income (loss)']:,.0f}")
        df=pd.DataFrame({"Item":["Operating revenues","Other operating expenses","Depreciation"],"Amount":[f["Total operating revenues"],f["Other operating expenses"],f["Depreciation"]]})
        chart(px.bar(df,x="Item",y="Amount",color="Item",color_discrete_sequence=[TEAL,GOLD,"#8E9DAB"],labels={"Amount":"US dollars"},text_auto=",.0f"),"finance")
        st.write(f"Operating revenues covered about {f['Total operating revenues']/f['Total operating expenses']:.1%} of the reported operating expenses. Depreciation is included in the operating loss, but is not a current cash payment. The report separately shows operating cash flow of ${f['Operating cash flow']:,.0f}. This is why we do not describe the full accounting loss as cash missing from the Village.")
        st.subheader("What we propose")
        st.write("Low-interest loans, grants and principal forgiveness could help make construction affordable. Funding decisions should also consider operating costs, maintenance and what residents can reasonably pay for water service. Eligibility and loan terms depend on the specific project and program.")
        table(t["finance"],"finance")
        refs(t,"FY24","AUDIT","P05","P06")
    elif page=="Community comparisons":
        st.header("How does Cuba compare with other communities?")
        st.write("We selected two other small New Mexico villages from the same FY2026–2030 ICIP. We included projects whose titles or categories clearly relate to drinking water or wastewater, and excluded storm drainage and mixed recreation projects. This compares the same type of planning record, not total government support.")
        p=t["nm_comparison"]
        chosen=st.multiselect("Choose villages",list(p.community.unique()),default=list(p.community.unique()))
        d=p[p.community.isin(chosen)]
        if d.empty:
            st.info("Choose at least one village to compare its infrastructure needs.")
        totals=d.groupby("community",as_index=False)[["funded_to_date_usd","not_yet_funded_usd","total_cost_usd"]].sum()
        totals["unfunded_pct"]=100*totals.not_yet_funded_usd/totals.total_cost_usd
        funding_chart(totals,"peer_dollars","community")
        chart(px.bar(totals,x="community",y="unfunded_pct",text_auto=".1f",color_discrete_sequence=[GOLD],labels={"community":"","unfunded_pct":"Percent not yet funded"},range_y=[0,110]),"peer_pct")
        st.write("Cuba has the largest dollar gap of these three villages, but Reserve and San Ysidro have higher percentages of their plans listed as unfunded. This shows how widespread the problem can be, and why a fair comparison needs both dollars and percentages. The sample cannot establish that Cuba receives less overall support.")
        populations=d.groupby("community",as_index=False).municipal_population_2020.first()
        totals=totals.merge(populations,on="community",how="left")
        totals["gap_per_2020_resident_usd"]=totals.not_yet_funded_usd/totals.municipal_population_2020
        st.subheader("Accounting for village size")
        chart(px.bar(totals,x="community",y="gap_per_2020_resident_usd",text_auto=",.0f",color_discrete_sequence=[TEAL],labels={"community":"","gap_per_2020_resident_usd":"Planned gap per 2020 municipal resident (USD)"}),"peer_per_person")
        st.write("Dividing by the 2020 Census population gives another way to understand the scale of each village's planned needs. This is not a household bill or the cost per water customer. Water systems can serve people outside municipal boundaries, as Cuba's own 2026 draft assessment illustrates.")
        table(totals,"community_totals")
        table(d,"community_projects")
        refs(t,"NMPEER","CENSUS","LALOMA_EA")
        st.divider()
        st.subheader("Examples from the state funding process")
        st.write("The September FY2027 DWSRF base and general supplemental list recommends two regional water projects to NMFA and separately lists pre-applications not recommended at that time. The table shows five examples. Cuba did not appear in the searchable text of the two September lists we examined. This does not establish whether Cuba applied in other rounds or received other financing.")
        pl=t["priority_examples"]
        chart(px.bar(pl,x="requested_usd",y="system",orientation="h",color="status",color_discrete_map={"Recommended":TEAL,"Not recommended at this time":GOLD},labels={"requested_usd":"Requested dollars","system":"","status":"September status"}),"priority")
        st.caption("Amounts are requests, not awards. Unreported scores remain blank.")
        table(pl,"priority_examples")
        refs(t,"PPL","PPLEC")
        st.divider()
        st.subheader("How other communities secured financing")
        st.write("The following projects show different ways communities have paid for water and wastewater upgrades. Grants and forgiven loan principal do not have to be repaid if the conditions are met. The amounts refer to individual reported projects, not annual budgets or a complete national sample.")
        cases=t["funding_cases"]
        selected=st.multiselect("Choose funding examples",list(cases.community),default=list(cases.community))
        c=cases[cases.community.isin(selected)].copy()
        if c.empty:
            st.info("Choose at least one funding example to see its financing breakdown.")
        c["nonrepayable_pct"]=100*c.nonrepayable_usd/c.reported_financing_usd
        display=c.rename(columns={"repayable_usd":"Repayable loans","nonrepayable_usd":"Grants and forgiven principal"})
        chart(px.bar(display,x=["Repayable loans","Grants and forgiven principal"],y="community",orientation="h",color_discrete_sequence=[TEAL,GOLD],labels={"value":"US dollars","community":"","variable":"Financing"}),"cases")
        for row in c.itertuples():
            st.markdown(f"**{row.community}, {row.state} — {row.project}**")
            st.write(row.result+". What Cuba can learn: "+row.lesson+".")
        st.write("Anthony is a New Mexico example of working with USDA when construction costs increase. Magdalena is another example of a small village obtaining a mix of grants and loans while still facing broader infrastructure costs; its 2024 report does not say that all the work was finished. Harrington used an affordability analysis and technical assistance to support a waterline project. Youngsville obtained partial loan forgiveness, and a small community near Lewes used a water-system partnership and fully forgiven loans. These outcomes illustrate possible approaches, not funding guarantees for Cuba.")
        table(c,"funding_cases")
        refs(t,"ANTHONY","MAG2024","EPACASE")
    elif page=="Funding and policy":
        st.header("16 actions for funding and delivery")
        st.write("Our research began with 16 possible problems. We turned them into proposals aimed at the organizations and programs that can actually help Cuba. The original point numbers are kept to match the presentation, but the actions are arranged by their common funding agency or initiative. We distinguish what the records show from what the Village and coalition propose to do.")
        p=t["barriers"]
        target=st.selectbox("Choose an organization or initiative",["All organizations and initiatives"]+list(p["target"].unique()))
        q=st.text_input("Search proposals",placeholder="Try planning, staffing, match or La Loma")
        if target!="All organizations and initiatives":
            p=p[p["target"]==target]
        p=p[p.astype(str).apply(lambda x:x.str.contains(q,case=False,regex=False)).any(axis=1)]
        if p.empty:
            st.info("No proposals match this search.")
        for name,group in p.groupby("target",sort=False):
            st.subheader(name)
            for row in group.itertuples():
                with st.expander(f"{row.section}. {row.action}"):
                    st.markdown("**What the program does**")
                    st.write(row.program)
                    st.markdown("**Who is responsible**")
                    st.write(row.responsible_agency)
                    st.markdown("**What we know about Cuba**")
                    st.write(row.documented_status)
                    st.markdown("**What Cuba could gain**")
                    st.write(row.potential_benefit)
                    st.markdown("**Our proposed next step**")
                    st.write(row.next_move)
                    for sid in row.source_ids.split(";"):
                        r=t["sources"].set_index("source_id").loc[sid]
                        st.markdown(f"[{r.title}]({r.url}) — {r.agency}")
        st.download_button("Download these proposals",p.to_csv(index=False),file_name="funding_proposals.csv",mime="text/csv")
        st.divider()
        funding_paths(t,"policy_paths")
        st.write("Use Financial models to explore the potential staffing costs, local match, waterline financing and planning grant calculations from the presentation.")
    elif page=="Financial models":
        financial_models(t)
    elif page=="Project milestones":
        st.header("From funding to completed infrastructure")
        st.write("Funding announcements, spending records and construction are different stages of a project. This ledger brings together the public records we have about Cuba's water projects and identifies a specific proposed next step. It does not assign work to an individual or claim that unknown permits or contracts are missing.")
        p=t["project_milestones"]
        selected=st.multiselect("Choose projects",list(p.project),default=list(p.project))
        d=p[p.project.isin(selected)]
        table(d,"project_milestones")
        for row in d.itertuples():
            with st.expander(row.project+" — "+row.record_date):
                st.write("**Recorded stage:** "+row.documented_stage)
                st.write("**Recorded funding:** "+row.documented_funding)
                st.write("**Agency to contact:** "+row.agency_to_contact)
                st.write("**Proposed next milestone:** "+row.next_milestone)
                for sid in row.source_ids.split(";"):
                    r=t["sources"].set_index("source_id").loc[sid]
                    st.markdown(f"[{r.title}]({r.url})")
        st.caption("Unverified means the available records do not establish a status. Unassigned means we have not assumed that an individual has accepted responsibility. J2445's reversion date is not a construction deadline.")
        st.subheader("The proposed 90-day route")
        roadmap()
        st.write("The goal is to move verified projects toward eligible applications, not to promise construction within 90 days. The Village and the responsible agencies decide whether and how each action is carried out.")
        refs(t,"P15","ICIP","P16","USACE","LALOMA_EA","SWS2025","LFC26Q4","CWSRF")
    else:
        st.header("Research sources and data")
        st.write("Every dataset has source IDs that point to the original records below. We use government documents and agency reports, with dates and descriptions so that readers can check the information. Some links describe funding rules rather than measured data.")
        q=st.text_input("Search source titles or agencies")
        s=t["sources"]
        d=s[s.astype(str).apply(lambda x:x.str.contains(q,case=False,regex=False)).any(axis=1)]
        table(d,"sources")
        for r in d.itertuples():
            st.markdown(f"[{r.source_id} — {r.title}]({r.url}) · {r.agency}")
        st.subheader("Other dated observations")
        st.write("These records include individual measurements and project details. They use different units and should not be added together.")
        table(t["observations"],"observations")
        st.subheader("Presentation model assumptions")
        st.write("These inputs are kept separately from reported funding and measurements. The provenance column explains which values are hypothetical, which are approximate public figures, and which are program limits.")
        table(t["model_inputs"],"model_inputs")
        st.markdown("[Research methods](https://github.com/anodization/ENG220-Team15/blob/main/docs/Research_Methods.md) · [Data guide](https://github.com/anodization/ENG220-Team15/blob/main/docs/Data_Guide.md)")
    st.divider()
    st.caption("ENG 220 Team 15 | Kareem El-kady, Mohammad Abdelrahman, Hatem Abuzahra, Gray Sherwood and Gunnar Casuse")

if __name__=="__main__":
    main()
