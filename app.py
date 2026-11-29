from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st
from analysis import load_and_clean
st.set_page_config(page_title='Cuba Water | Team 15',layout='wide')
st.title('Cuba Water Infrastructure Coalition')
st.caption('UNM ENG 220 · Team 15 · Evidence, funding pathways and community advocacy')
st.warning('Historical records, not a live project-status or drinking-water safety assessment. Current balances and corrective actions require Village confirmation.')
@st.cache_data
def data(): return load_and_clean()
t=data(); w=t['projects'].query("sector != 'Other'")
page=st.sidebar.radio('Explore',['Overview','Capital projects','System deficiencies','Agency assistance','Utility finances','Funding & policy','Sources & gaps'])
def table(df,name):
    st.dataframe(df,hide_index=True,use_container_width=True)
    st.download_button('Download CSV',df.to_csv(index=False),file_name=name+'.csv',mime='text/csv',key=name)
if page=='Overview':
    cols=st.columns(4)
    for c,label,value in zip(cols,['Planned capital cost','Not yet funded (plan)','Funded to date (plan)','Deficiency entries (2025)'],[f'${w.total_cost_usd.sum()/1e6:.3f}M',f'${w.not_yet_funded_usd.sum()/1e6:.3f}M',f'${w.funded_to_date_usd.sum()/1e6:.3f}M',len(t['deficiencies'])]):c.metric(label,value)
    st.markdown('### What the evidence tells us')
    st.write('Four water/wastewater projects are listed in the FY 2026–2030 ICIP. The notice of February 2025 identified historical deficiencies in both equipment and institutional capacity. Neither document establishes current project completion or corrective action.')
    st.plotly_chart(px.bar(w,x=['funded_to_date_usd','not_yet_funded_usd'],y='project',orientation='h',labels={'value':'USD','variable':'ICIP field'},title='Capital plan funding components'),use_container_width=True)
    st.markdown('### Coalition proposal')
    st.write('Village-led priorities; technical and grant-readiness assistance; evidence-backed funding requests; and policy advocacy. No partnership or eligibility is assumed.')
elif page=='Capital projects':
    sector=st.multiselect('Sector',list(t['projects'].sector.unique()),default=['Drinking water','Wastewater'])
    d=t['projects'][t['projects'].sector.isin(sector)]
    st.plotly_chart(px.bar(d,x='project',y=['funded_to_date_usd','not_yet_funded_usd'],labels={'value':'USD','variable':'ICIP field'}),use_container_width=True)
    table(d,'capital_projects')
    st.caption('Source: DFA FY 2026–2030 ICIP, page 49. Not an award ledger. Other projects excluded by default.')
elif page=='System deficiencies':
    cats=st.multiselect('Category',list(t['deficiencies'].category.unique()),default=list(t['deficiencies'].category.unique()))
    d=t['deficiencies'][t['deficiencies'].category.isin(cats)]
    st.plotly_chart(px.bar(d.groupby('category').size().rename('entries').reset_index(),x='entries',y='category',orientation='h'),use_container_width=True)
    table(d,'deficiencies');st.caption('February 5, 2025 notice; 12 entries, not 12 separate confirmed current violations. Current closure status unknown.')
elif page=='Agency assistance':
    a=t['assistance'].copy(); a['year']=a.date.dt.year
    yr=st.slider('Year range',2021,2026,(2021,2026)); d=a[a.year.between(*yr)]
    st.plotly_chart(px.bar(d.groupby(['year','action']).size().rename('entries').reset_index(),x='year',y='entries',color='action'),use_container_width=True)
    table(d,'assistance');st.caption('Selected 2021–2026 DWW entries; 2026 partial through September 14. Recorded actions do not establish awards or repairs.')
elif page=='Utility finances':
    f=t['finance'].set_index('metric').amount_usd
    a,b,c=st.columns(3)
    a.metric('FY2024 operating revenues',f"${f['Total operating revenues']:,.0f}")
    b.metric('FY2024 operating expenses',f"${f['Total operating expenses']:,.0f}")
    c.metric('FY2024 operating loss',f"${-f['Operating income (loss)']:,.0f}")
    d=t['finance'][t['finance'].metric.isin(['Total operating revenues','Total operating expenses'])]
    st.plotly_chart(px.bar(d,x='metric',y='amount_usd',labels={'amount_usd':'USD'}),use_container_width=True)
    table(t['finance'],'finance')
    st.caption('FY2024 financial audit, printed pp. 18–22. Operating loss includes depreciation; it is not cash loss or a capital funding gap. Later special audit may revise figures; obtain it before multi-year comparisons.')
elif page=='Funding & policy':
    q=st.text_input('Search 16 barriers (e.g. staffing, match, engineering)')
    b=t['barriers']; b=b[b.astype(str).apply(lambda x:x.str.contains(q,case=False,regex=False)).any(axis=1)]
    for row in b.itertuples():
        with st.expander(f'{row.section}. {row.barrier}'):
            st.write(row.evidence_status);st.write(row.next_question)
            for s in row.source_ids.split(';'):
                record=t['sources'].set_index('source_id').loc[s];st.markdown(f'[{record.title}]({record.url})')
    st.subheader('Illustrative matching calculator')
    cost=st.number_input('Project cost (USD)',min_value=0,value=2000000,step=10000)
    federal=st.slider('Federal share (%)',0,100,75)
    st.metric('Illustrative local match',f'${cost*(100-federal)/100:,.0f}')
    st.caption('Scenario only, not an award or eligibility determination. Default reflects the 2025 USACE announcement.')
else:
    table(t['sources'],'sources');table(t['observations'],'observations')
    st.subheader('Records still needed');st.write('Current project ledger, updated ICIP, certified operator roster, corrective action log, pressure and outage time series, annual production and billing, funding applications and audit follow-up, and approved stakeholder notes.')
