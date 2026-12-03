# Research methods

## 1. What we wanted to find out
Our project looks at why Cuba has difficulty funding and completing its water infrastructure projects. We wanted to find out whether the main problem is the cost of the equipment, the ability to apply for money, a shortage of staff, or a combination of these things. Our 16 research questions became practical proposals aimed at the organizations that can help: the Water Trust Board, NMFA, DFA, state policy and regional partnerships, and federal water programs. We keep the original question numbers and group the proposals by the organizations and programs that could help carry them out.

## 2. Finding the data
We used state and federal government records because they tell us what was actually reported, rather than just what someone thinks happened. We looked for the Village of Cuba's capital improvement plan (entity 29003), the public water system (NM3509023), and the Village water and sewer fund (#500). We also looked at funding program rules and examples from other small communities. These identifiers are important because the Village, the school district and the surrounding ZIP code are not the same area.

The capital plan on page 49 lists the estimated cost, funding already listed and remaining planned requests for each project. We read the table itself rather than relying on copied PDF text because the numbers can appear out of order when extracted. We kept all six Village entries but separated the four water and wastewater projects from park projects.

The February 2025 NMED notice gives us a list of problems from an August 2024 survey. We grouped the entries by the part of the system involved. Drinking Water Watch lists different kinds of help given to the water system, including engineering reviews and technical assistance. The FY2024 audit contains the utility's revenues, expenses and cash flow. These are three different kinds of records, and we do not add them together.

## 3. Putting the records into CSV files
The tables in data/ are manually copied or summarized from the cited public records. Each row represents one project, notice entry, assistance action, financial line or other observation. Rows based on public records have a source ID that points to sources.csv. The example model costs are identified separately in model_inputs.csv. The original link and date are listed there. The research questions also have source IDs for the corresponding laws or programs.

## 4. Cleaning and checking the numbers
Python reads the CSVs with pandas. We remove dollar signs, commas and unnecessary spaces from money fields so they can be used for math. Dates are converted to a standard format. We check that all 14 research files and their required columns are present, that project amounts are not missing or negative, and that IDs and source references are valid. The dashboard reads the current CSVs on each rerun rather than keeping an old copy in memory. We do not replace unknown amounts with zero.

For each project, we check that funded to date + not yet funded = total project cost. We also check that the five annual requests add up to the not-yet-funded amount. The audit figures are checked by subtracting operating expenses from operating revenues. We keep separate assistance entries that occurred on the same day when their action codes differ.

## 5. Comparing communities
We chose San Ysidro and Reserve as small New Mexico villages with water projects listed in the same FY2026–2030 municipal plan. We include drinking water and wastewater projects identified by their titles or categories, including a wastewater plant listed under facilities. We exclude storm drainage and mixed recreation projects. The comparison shows planned cost and remaining need in dollars, as a percentage of the plan, and divided by the 2020 Census municipal population. The last measure is not a water bill because service boundaries can differ from Village boundaries. We do not use this as a ranking of all New Mexico villages or actual government awards.

We also looked at the September 2026 DWSRF lists for examples of applications at different stages. A project recommended for financing is not automatically funded. We did not locate Cuba by name in the searchable text of the two September lists; that is not proof it never applied or received funding elsewhere.

For national examples, we used USDA, EPA and New Mexico Legislative Finance Committee accounts of projects that received financing. We separated loans that must be repaid from grants and loan principal forgiveness. These are individual funded projects with different costs and dates, not equivalent annual budgets or a national average. Some projects were still in progress when their sources were published. The purpose is to learn how other communities assembled financing, not prove that Cuba was treated unfairly.

## 6. Making the graphs
The Python script creates bar graphs for project funding, deficiency categories, assistance over time, finances and community comparisons. Plotly makes interactive versions in Streamlit. MATLAB reads the same CSVs for another way to reproduce selected graphs. The app allows users to filter records and download tables so they can check the numbers themselves.

## 7. What the data can and cannot tell us
The records show a large planned funding gap and historical maintenance and financial problems. They do not identify every cause of delays or establish current water safety. Operating loss includes depreciation, which is not the same as cash paid out. The ICIP is a planning document, not a record of money spent. Our suggestions are based on these findings and on how funding programs work, not on a claim that the Village has already agreed to them.

## 8. Desalination funding and project status
We read the 2025 NMED Strategic Water Supply selection list and the LFC capital outlay report for June 2026 (page 24, J2445). The $11.7 million design selection and the $1.5 million construction appropriation are different records. For the construction appropriation we checked that $1,128,779 expended plus $371,221 remaining equals $1.5 million. The $520,141 spent in the last quarter is already part of the cumulative spending. It would be wrong to add the two funding records to the ICIP or use spending as a measure of physical progress. We kept blank values for amounts not established by the sources.

We made a project funding matrix and a dated milestone ledger from the records. For each project, we list the documented stage, funding information, the agency we would contact and a proposed next step. We do not invent contractor names, permits, owner assignments or construction dates. The 90-day plan describes what the Village and a proposed coalition could work toward, rather than guaranteed outcomes.

## 9. How we calculated the financial models
The models use a separate CSV of inputs so that readers can tell which numbers are from public records and which are assumptions. Python and MATLAB calculate the same examples. The dashboard also lets readers change the inputs.

- **Staffing:** Dedicated annual wage W compared with shared cost r × h, where r is hourly rate and h is hours. W/r gives the crossover: $47,500 / $65 per hour = about 731 hours/year. This is a wage-only example, not a real staffing quote; it excludes benefits, travel, emergency support and other costs.
- **La Loma:** Federal share = cost × federal percentage; local share = cost minus federal share. Potential remaining local share = max(local share minus hypothetical eligible assistance, 0). The approximate $2 million and 75/25 split come from the USACE announcement. The second example uses an unverified initial local share of $470,469 and an assumed $250,000 state contribution. Subtracting them gives $220,469.
- **Waterline:** Repayable principal = cost × (1 minus nonrepayable percentage). At the $4.8 million total estimate, 100% loan, 90% forgiveness and 75% grant leave $4.8M, $480K and $1.2M in principal. The plan separately lists $4.7M not yet funded. The optional equal annual payment is P/n at zero interest or P × r / (1 − (1+r)^(-n)) for a fixed positive annual rate r and n years. This is an illustrative loan with no fees, not an actual agency offer.
- **USDA planning grant:** Maximum potential grant = min(0.75 × eligible cost, $60,000). Applicant portion = eligible cost minus grant. At $80,000, the amounts are $60,000 and $20,000. Actual grant eligibility and amounts depend on USDA.

Run analysis.py to generate all Python figures and cleaned tables. Run matlab/plot_financial_models.m to reproduce the four model figures and the J2445 balance chart using the same inputs. Neither script needs live access to the source websites.
