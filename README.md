# Cuba, New Mexico | Water Infrastructure and Funding
ENG 220 — Team 15, University of New Mexico

**[Open our Streamlit dashboard](https://eng220-team15-2026.streamlit.app/)**

## About our project
Cuba is a small village in New Mexico with important water and wastewater projects that need funding, engineering work and long-term support. Our goal is to understand why these projects are difficult to finish and how the Village could get the resources it needs. We propose bringing together engineers, water operators, community leaders, funding agencies and policymakers to support the Village. We also compare Cuba with other communities so the same approach can be useful elsewhere.

## Team members
- Kareem El-kady (Prime minister)
- Mohammad Abdelrahman
- Hatem Abuzahra
- Gray Sherwood
- Gunnar Casuse

## What we found
The FY2026–2030 state capital plan lists four water and sewer projects in Cuba, totaling $14.479 million. Of that amount, $10.261 million (70.9%) was listed as not yet funded. This is a planning record, not the Village's current bank balance. A February 2025 state notice lists 12 water-system deficiencies. The FY2024 water and sewer fund reported a $749,901 operating loss, including depreciation. These records help explain why repairs, staffing and affordable financing all matter. They do not establish the current condition of every facility.

Our comparisons include San Ysidro and Reserve from the same capital plan, selected New Mexico DWSRF applications, and funding examples from Magdalena, Anthony and other states. We also compare planned needs per 2020 municipal resident, rather than treating the Village population as the water system's customer count.

## Repository guide
| File or folder | What it contains |
| --- | --- |
| streamlit_app.py | Main dashboard |
| app.py | Small compatibility file for the existing hosted app |
| analysis.py | Reads and checks data and creates graphs |
| data/ | CSV files with the research records and source links |
| docs/Research_Methods.md | How we collected, cleaned and analyzed the data |
| docs/Data_Guide.md | Explanation of every dataset and its columns |
| docs/POLICY_ROADMAP.md | Our proposed approach to funding and policy |
| docs/PROJECT_STATUS_TEMPLATE.csv | Blank project tracking sheet for Village use |
| matlab/plot_water_data.m | MATLAB version of selected graphs |
| .devcontainer/ | Setup for GitHub Codespaces |
| tests/ | Checks for the Python analysis |

## Run the dashboard on your computer

### 1. Install Python
Download Python 3.11 or 3.12 from https://www.python.org/downloads/. On Windows, check **Add Python to PATH** during installation. Install VS Code from https://code.visualstudio.com/ if you want an editor. Git is optional: https://git-scm.com/downloads.

### 2. Get the project
On GitHub, click the green **Code** button, select **Download ZIP**, and extract it. Or, if Git is installed:
```bash
git clone https://github.com/anodization/ENG220-Team15.git
cd ENG220-Team15
```
Open the extracted project folder in VS Code, then select Terminal > New Terminal. Make sure the terminal is in the folder containing requirements.txt.

### 3. Install dependencies and start the app
Windows PowerShell:
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe analysis.py
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```
If you installed Python 3.12, replace -3.11 with -3.12. If the py launcher is missing, use python -m venv .venv.

macOS/Linux:
```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python analysis.py
.venv/bin/python -m streamlit run streamlit_app.py
```
Open http://localhost:8501 if the browser does not open automatically. Press Ctrl+C in the terminal to stop the app. The analysis step saves cleaned tables to output/ and charts to figures/; the dashboard also reads the original CSVs directly through the cleaning functions.

### GitHub Codespaces (no local Python installation needed)
Click Code > Codespaces > Create codespace on main. The development container installs the dependencies and forwards port 8501. Open the terminal and run:
```bash
python -m streamlit run streamlit_app.py
```
Open port 8501 in the Ports tab. Codespaces usage limits may apply.

### MATLAB
Open MATLAB R2020b or newer, change the Current Folder to this repository, and run:
```matlab
run('matlab/plot_water_data.m')
```
The script reads the same CSVs and exports figures to figures/. MATLAB is optional; the web dashboard uses Python only.

## Sources and interpretation
See [the data guide](docs/Data_Guide.md), [research methods](docs/Research_Methods.md) and [source list](data/sources.csv). Public records refer to specific dates. A funding request is not an award, a listed award is not a disbursement, and an old deficiency is not necessarily unresolved today. The team proposes a coalition; it is not an official Village organization.
