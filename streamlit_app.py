"""Public research dashboard for ENG 220 Team 15."""
import pandas as pd
import plotly.express as px
import streamlit as st
from analysis import load_and_clean

TEAL = "#177E89"
GOLD = "#D59A44"
PAGES = ["Project overview", "Capital projects", "System deficiencies",
         "Agency assistance", "Utility finances", "Community comparisons",
         "Funding and policy", "Research sources"]

@st.cache_data
def data():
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
    names={"funded_to_date_usd":"Funded to date","not_yet_funded_usd":"Not yet funded"}
    long=df.rename(columns=names)
    fig=px.bar(long,x=list(names.values()),y=y,orientation="h",
               color_discrete_sequence=[TEAL,GOLD],labels={"value":"US dollars",y:""})
    fig.update_layout(barmode="stack",yaxis=dict(autorange="reversed"))
    fig.update_xaxes(tickprefix="$",tickformat="~s")
    chart(fig,key)

def main():
    st.set_page_config(page_title="Cuba Water Research | Team 15",layout="wide",initial_sidebar_state="expanded")
    st.markdown("""<style>
    section[data-testid="stSidebar"] {min-width: 280px;}
    section[data-testid="stSidebar"] div.stButton button {justify-content:flex-start; text-align:left; min-height:43px; border-radius:7px; font-weight:550;}
    .block-container {padding-top:2.4rem; max-width:1350px;}
    </style>""", unsafe_allow_html=True)
    if "water_page" not in st.session_state:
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
    t=data()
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
        st.subheader("Our coalition proposal")
        st.write("We propose that Cuba receive support for the projects that are most important to the Village. A coalition of community members, engineers, water operators, funding specialists, attorneys and policymakers could help prepare designs and grant applications, build funding requests backed by evidence, and advocate for policies that make it easier for rural communities to improve their infrastructure. The Village would remain responsible for its decisions.")
        st.subheader("How this can help other rural communities")
        st.write("Our approach is to identify the local problem, gather reliable records, find the funding programs that fit it, and keep track of the project through construction. Other communities can use the same approach even if their infrastructure needs are different. Our comparison page shows examples of both unmet needs and successful financing.")
        st.info("This research uses dated public records. The capital plan is not a current award ledger, and past deficiencies do not establish current drinking-water safety. This is a student research project, not an official Village website.")
        st.subheader("Funding shown in Cuba's capital plan")
        funding_chart(w,"overview_funding")
        refs(t,"ICIP","NOV","FY24","NMPEER")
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
    elif page=="System deficiencies":
        st.header("Problems identified in the water system")
        st.write("The New Mexico Environment Department (NMED) inspects public water systems. A February 2025 notice lists 12 deficiencies following an August 2024 sanitary survey. We grouped those entries by the part of the system involved, rather than counting them as separate current violations.")
        cats=st.multiselect("Choose categories",list(t["deficiencies"].category.unique()),default=list(t["deficiencies"].category.unique()))
        d=t["deficiencies"][t["deficiencies"].category.isin(cats)]
        counts=d.groupby("category").size().rename("entries").reset_index().sort_values("entries")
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
        groups=d.groupby(["year","action"]).size().rename("entries").reset_index()
        fig=px.bar(groups,x="year",y="entries",color="action",labels={"entries":"Recorded actions","year":"Year","action":"Action"})
        fig.update_xaxes(dtick=1,range=[yr[0]-.5,yr[1]+.5])
        chart(fig,"assistance")
        st.caption("2026 is a partial year. A blank year means no actions were listed in this extract, not that no assistance occurred.")
        st.write("The records show that Cuba has already received some forms of help. They do not say how much money was awarded or whether individual repairs were completed. Our proposal is to connect these assistance programs with specific Village priorities and track the work that follows.")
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
        st.header("Funding programs and policy solutions")
        st.write("Our 16 research questions cover barriers from planning and funding through construction and maintenance. The programs listed here are possible resources for Cuba. We use the original laws and agency descriptions to explain what each program does, rather than assuming the Village qualifies or has been denied.")
        explanations=[
        "The 2026 law ranks projects using readiness, matching contributions, regional impact, public health and other criteria. Completed designs and a clear explanation of need may help an eligible application.",
        "NMFA offers eligible systems free planning and professional assistance, including engineering, mapping, accounting and legal work. This could help Cuba prepare projects it cannot afford to design alone.",
        "HB 109 temporarily allows qualifying Water Project Fund financing without individual legislative approval through the statutory 2029 deadline. This may reduce a step in the approval process.",
        "NMFA describes funding from senior severance tax bond proceeds and the Water Trust Fund. The coalition could examine whether project readiness or limited statewide money is a barrier.",
        "DWSRF supports eligible water sources, treatment, lines, storage and controls. Cuba's drinking-water projects can be screened against those uses.",
        "NMFA lists zero-interest loans for disadvantaged public entities and possible principal forgiveness. The Village's ability to repay matters as much as the construction cost.",
        "The ICIP records local infrastructure priorities. A clear project scope and priority list can help the Village explain its needs to agencies and lawmakers.",
        "Capital outlay is state funding for physical infrastructure. A request should describe the work, cost, ownership and the project phase it would complete.",
        "The New Mexico Match Fund can help eligible applicants meet federal matching requirements. This could make a federal partnership more affordable.",
        "New Mexico's Regional Water System Resiliency Act creates a framework for regional water authorities. Shared operators or services may reduce pressure on small systems.",
        "EPA describes several partnership options, including informal cooperation and contract services. The Village could explore these without immediately giving up ownership.",
        "The 2025 USACE announcement describes a phased La Loma project and a 75/25 cost share; the January 2026 draft assessment describes a later proposed tank size. The Village's actual obligations depend on the project agreement and phase.",
        "USDA Rural Development offers loans and grants for eligible rural water and sewer projects. Combining programs may help address a larger infrastructure need.",
        "USDA's predevelopment grants can cover up to the lesser of $60,000 or 75% of eligible planning costs. The remaining match still needs to come from eligible sources.",
        "DFA's Capital Navigation and Funding Bureau helps communities identify funding options. It could help match Cuba's projects to the right programs.",
        "NMED's capital outlay process includes agreements, project management and reimbursements. Tracking those steps can help identify why an awarded project is delayed."
        ]
        q=st.text_input("Search barriers or programs",placeholder="Try staffing, match or engineering")
        for row in t["barriers"].itertuples():
            description=explanations[int(row.section)-1]
            if q.lower() not in (row.barrier+" "+description+" "+row.next_question).lower():
                continue
            with st.expander(f"{row.section}. {row.barrier}"):
                st.write(description)
                st.caption("Evidence: "+row.evidence_status)
                st.write("Question for the coalition: "+row.next_question)
                for sid in row.source_ids.split(";"):
                    r=t["sources"].set_index("source_id").loc[sid]
                    st.markdown(f"[{r.title}]({r.url}) — {r.agency}")
        st.subheader("Matching funds calculator")
        st.write("Some federal programs require the local applicant to cover part of a project. The example starts with the $2 million and 75% federal share announced by USACE for La Loma in April 2025. Change the cost and percentage to see how the local share changes.")
        cost=st.number_input("Project cost (USD)",min_value=0,value=2000000,step=10000)
        federal=st.slider("Federal share (%)",0,100,75)
        a,b=st.columns(2)
        a.metric("Federal share",f"${cost*federal/100:,.0f}")
        b.metric("Local share",f"${cost*(100-federal)/100:,.0f}")
        st.caption("Illustration only; the calculator does not establish eligibility or a current obligation.")
        refs(t,"P12","P09")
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
        st.markdown("[Research methods](https://github.com/anodization/ENG220-Team15/blob/main/docs/Research_Methods.md) · [Data guide](https://github.com/anodization/ENG220-Team15/blob/main/docs/Data_Guide.md)")
    st.divider()
    st.caption("ENG 220 Team 15 | Kareem El-kady, Mohammad Abdelrahman, Hatem Abuzahra, Gray Sherwood and Gunnar Casuse")

if __name__=="__main__":
    main()
