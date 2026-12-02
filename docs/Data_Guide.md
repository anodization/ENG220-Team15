# Guide to our data

All files are in data/. Money is in US dollars unless stated otherwise. A source_id is a short label that connects a row to the original document in sources.csv.

## projects.csv
Each row is a project from the Village's FY2026–2030 capital plan, page 49.
- project_id: state project number; rank: order within the plan's priority year (not a statewide funding score).
- project: short project name; sector: our drinking water, wastewater or other classification.
- funded_to_date_usd: money listed as funded when the plan was made.
- fy2026_usd through fy2030_usd: amounts requested for those fiscal years.
- total_cost_usd: total planned cost; not_yet_funded_usd: amount the plan says still needs funding.
- phased: whether the project was listed as having phases; source_id: ICIP.
The two park projects are included for transparency but excluded from water totals.

## deficiencies.csv
One row is one entry in the February 2025 notice. entry_id is our row number, code is the state deficiency code, facility is the location, category is our grouping, finding is a short explanation, survey_date and notice_date are the dates of inspection and notice, and current_status records whether closure is known. Unknown is not a claim that the issue still exists.

## assistance.csv
One row is a recorded action. date is when it was recorded, action_code is the state's code, action is its description, and source_id points to Drinking Water Watch. The selected years are 2021 through September 14, 2026. Counts are not dollars, repairs or all support from every agency.

## finance.csv
One row is a line from the FY2024 financial report. fiscal_year is the year, fund identifies the utility, metric is the accounting item, amount_usd is the reported amount, and printed_page points to the page in the report. Negative values are losses or negative cash flow. Subtotals overlap, so never sum every row. Depreciation is an accounting expense.

## observations.csv
Each row records a specific dated fact or proposal: date (YYYY-MM-DD or YYYY-MM when only a month is reported), metric, value, unit, meaning and source_id. The meaning column explains important limits, such as whether a tank was planned or a pressure reading was local. Values in different units should not be graphed together.

## barriers.csv
Each row is one of our 16 research questions. section is the question number, barrier is the possible obstacle, source_ids are separated by semicolons, next_question is what the coalition would ask, and evidence_status distinguishes historical evidence from unconfirmed causes. P01–P16 refer to the matching policy sources.

## sources.csv
source_id is the lookup key, agency is the publisher, title identifies the record, record_date gives its date or period, url opens the record, and scope_note explains its use. Some sources describe the same program from different angles. They are references, not independent statistical observations.

## nm_comparison.csv
One row is a water or wastewater project in the same FY2026–2030 ICIP. community and entity_code identify the village; project_id and project identify the project; sector is our classification; funded_to_date_usd, not_yet_funded_usd and total_cost_usd have the same meaning as in projects.csv; printed_page is the original page. Cuba appears again for comparison only, so do not add this table to projects.csv. Group by community to calculate totals, and divide the gap by total cost to get the unfunded percentage. municipal_population_2020 is the Census count inside each village's boundaries, repeated for each project; population_source_id links to the Census. Use one population value per village, not their sum. Dividing the planned gap by the population shows scale, not a water bill or the number of utility customers.

## funding_cases.csv
One row is a selected project reported by USDA, EPA or the New Mexico Legislative Finance Committee. community and state identify the location; year is the obligation year (Anthony) the Magdalena report year or EPA case cohort year; project describes the work; repayable_usd is the loan portion after forgiveness; nonrepayable_usd is grants plus forgiven principal; reported_financing_usd is their sum, not necessarily full project cost; funding_program identifies the programs; result describes what the source reported; lesson is our interpretation. These cases are not directly comparable to the ICIP planning gap.

## priority_examples.csv
One row is an example from the September FY2027 DWSRF base/general supplemental list. system, system_id, county and population_served describe the public water system; project is its proposed work; requested_usd is its request; status says whether it was recommended in that cycle; score is the published rank score when present. Empty scores were not reported for the listed pre-applications. This is a selected sample, not a complete statewide list.
