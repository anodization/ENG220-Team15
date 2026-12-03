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
Each row is one of our 16 proposed actions. section is the original question number, target is the common organization or initiative, action is the proposal title, responsible_agency lists the actual decision makers, program explains the funding or policy tool, documented_status describes what the available records show, potential_benefit explains why it could help, and next_move is our proposed action. source_ids are separated by semicolons; P01–P16 are the matching policy references. The rows are grouped by the organization or initiative that each proposal targets.

## sources.csv
source_id is the lookup key, agency is the publisher, title identifies the record, record_date gives its date or period, url opens the record, and scope_note explains its use. Some sources describe the same program from different angles. They are references, not independent statistical observations.

## nm_comparison.csv
One row is a water or wastewater project in the same FY2026–2030 ICIP. community and entity_code identify the village; project_id and project identify the project; sector is our classification; funded_to_date_usd, not_yet_funded_usd and total_cost_usd have the same meaning as in projects.csv; printed_page is the original page. Cuba appears again for comparison only, so do not add this table to projects.csv. Group by community to calculate totals, and divide the gap by total cost to get the unfunded percentage. municipal_population_2020 is the Census count inside each village's boundaries, repeated for each project; population_source_id links to the Census. Use one population value per village, not their sum. Dividing the planned gap by the population shows scale, not a water bill or the number of utility customers.

## funding_cases.csv
One row is a selected project reported by USDA, EPA or the New Mexico Legislative Finance Committee. community and state identify the location; year is the obligation year (Anthony), the Magdalena report year, or the EPA case cohort year; project describes the work; repayable_usd is the loan portion after forgiveness; nonrepayable_usd is grants plus forgiven principal; reported_financing_usd is their sum, not necessarily full project cost; funding_program identifies the programs; result describes what the source reported; lesson is our interpretation. These cases are not directly comparable to the ICIP planning gap.

## priority_examples.csv
One row is an example from the September FY2027 DWSRF base/general supplemental list. system, system_id, county and population_served describe the public water system; project is its proposed work; requested_usd is its request; status says whether it was recommended in that cycle; score is the published rank score when present. Empty scores were not reported for the listed pre-applications. This is a selected sample, not a complete statewide list.

## desalination.csv
One row is one dated funding record. record_id identifies the selection or appropriation; record_date is the source period; program, scope and record_type describe what the funding is for and what stage it is at. amount_usd is the reported selection or appropriation amount. expended_usd is cumulative spending and last_quarter_expended_usd is spending during the quarter (already included in the cumulative figure); balance_usd is the reported remaining appropriation. projected_gpd is the estimated gallons of potable water per day. reversion_date is when an appropriation is scheduled to revert, not when construction must be complete. reported_phase, reported_rating and reported_status are the agency's reporting fields; source_id links to the record. A blank cell means the source does not give that information or the field does not apply. Do not sum selection and appropriation amounts as available cash.

## funding_paths.csv
One row is one project or scope. project names the work, primary_path is the first program to investigate, other_path is another possible route, what_to_verify lists the important eligibility or scope questions, and source_ids point to the relevant records. These are proposed paths, not confirmed offers.

## project_milestones.csv
One row is one project scope or funding record. project identifies it; record_date is the date or period of the evidence; documented_stage and documented_funding summarize what the source establishes; agency_to_contact is our suggested contact; next_milestone is the proposed next action. permit_status, contractor_or_bid, assigned_owner and target_date make uncertainty visible. Unverified is not a finding that the item is missing, and unassigned does not mean nobody at the Village is working on it. The reversion date for J2445 is a funding date. source_ids link to evidence.

## model_inputs.csv
One row is one input to a calculation. model identifies which of the four models uses it; parameter is its variable name; value and unit give the numerical input; provenance explains where the number comes from and whether it is a program rule, a historical estimate or an example assumption. This file is not a dataset of actual spending or employment costs.
