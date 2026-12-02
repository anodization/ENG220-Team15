# Research methods

## 1. What we wanted to find out
Our project looks at why Cuba has difficulty funding and completing its water infrastructure projects. We wanted to find out whether the main problem is the cost of the equipment, the ability to apply for money, a shortage of staff, or a combination of these things. Our 16 research questions cover these different possibilities.

## 2. Finding the data
We used state and federal government records because they tell us what was actually reported, rather than just what someone thinks happened. We looked for the Village of Cuba's capital improvement plan (entity 29003), the public water system (NM3509023), and the Village water and sewer fund (#500). We also looked at funding program rules and examples from other small communities. These identifiers are important because the Village, the school district and the surrounding ZIP code are not the same area.

The capital plan on page 49 lists the estimated cost, funding already listed and remaining planned requests for each project. We read the table itself rather than relying on copied PDF text because the numbers can appear out of order when extracted. We kept all six Village entries but separated the four water and wastewater projects from park projects.

The February 2025 NMED notice gives us a list of problems from an August 2024 survey. We grouped the entries by the part of the system involved. Drinking Water Watch lists different kinds of help given to the water system, including engineering reviews and technical assistance. The FY2024 audit contains the utility's revenues, expenses and cash flow. These are three different kinds of records, and we do not add them together.

## 3. Putting the records into CSV files
The tables in data/ are manually copied or summarized from the cited public records. Each row represents one project, notice entry, assistance action, financial line or other observation. Every row has a source ID that points to sources.csv. The original link and date are listed there. The research questions also have source IDs for the corresponding laws or programs.

## 4. Cleaning and checking the numbers
Python reads the CSVs with pandas. We remove dollar signs, commas and unnecessary spaces from money fields so they can be used for math. Dates are converted to a standard format. We check for missing or negative project amounts, repeated IDs and source IDs that do not exist. We do not replace unknown amounts with zero.

For each project, we check that funded to date + not yet funded = total project cost. We also check that the five annual requests add up to the not-yet-funded amount. The audit figures are checked by subtracting operating expenses from operating revenues. We keep separate assistance entries that occurred on the same day when their action codes differ.

## 5. Comparing communities
We chose San Ysidro and Reserve as small New Mexico villages with water projects listed in the same FY2026–2030 municipal plan. We include drinking water and wastewater projects identified by their titles or categories, including a wastewater plant listed under facilities. We exclude storm drainage and mixed recreation projects. The comparison shows planned cost and remaining need in dollars, as a percentage of the plan, and divided by the 2020 Census municipal population. The last measure is not a water bill because service boundaries can differ from Village boundaries. We do not use this as a ranking of all New Mexico villages or actual government awards.

We also looked at the September 2026 DWSRF lists for examples of applications at different stages. A project recommended for financing is not automatically funded. We did not locate Cuba by name in the searchable text of the two September lists; that is not proof it never applied or received funding elsewhere.

For national examples, we used USDA, EPA and New Mexico Legislative Finance Committee accounts of projects that received financing. We separated loans that must be repaid from grants and loan principal forgiveness. These are individual funded projects with different costs and dates, not equivalent annual budgets or a national average. Some projects were still in progress when their sources were published. The purpose is to learn how other communities assembled financing, not prove that Cuba was treated unfairly.

## 6. Making the graphs
The Python script creates bar graphs for project funding, deficiency categories, assistance over time, finances and community comparisons. Plotly makes interactive versions in Streamlit. MATLAB reads the same CSVs for another way to reproduce selected graphs. The app allows users to filter records and download tables so they can check the numbers themselves.

## 7. What the data can and cannot tell us
The records show a large planned funding gap and historical maintenance and financial problems. They do not identify every cause of delays or establish current water safety. Operating loss includes depreciation, which is not the same as cash paid out. The ICIP is a planning document, not a record of money spent. Our suggestions are based on these findings and on how funding programs work, not on a claim that the Village has already agreed to them.
