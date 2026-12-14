
# Poland Regional Socioeconomic Dynamics Dashboard (GUS BDL)

An interactive data analytics web application built with **Python**, **Streamlit**, and **Plotly** that explores socioeconomic polarization across all **380 Polish powiats (counties)** and **16 voivodeships** from **2002 to 2025**.

## Key Features

- **Automated ETL Pipeline (`src/etl.py`):** Fetches paginated regional panel data directly from the Statistics Poland (GUS Bank Danych Lokalnych) REST API, maps TERYT administrative codes to voivodeships, and builds a clean 9,110-row longitudinal dataset.
- **Interactive Choropleth Maps:** Toggle between **Powiat (380 counties)** and **Voivodeship (16 regions)** levels with a switchable **Robust (5th–95th percentile)** color scale to prevent urban outliers from distorting regional gradients.
- **Statistical & Correlation Analysis:** Dynamically computes **Pearson ($r$)** and **Spearman ($\rho$)** correlation coefficients alongside OLS regression trendlines between wages, net migration, and population density.
- **Longitudinal Comparison (2002–2025):** Multi-select time-series trajectories comparing economic and demographic shifts across chosen counties.
- **Regional Rankings & Export:** Top-10 and Bottom-10 county leaderboards with one-click filtered CSV export.

## Project Structure

    gus-socioeconomic-dashboard/
    ├── data/
    │   ├── gus_powiats.csv                 # Cleaned panel dataset (2002–2025)
    │   ├── poland_voivodeships.geojson     # Voivodeship boundaries
    │   └── poland_powiats.geojson          # Powiat boundaries
    ├── src/
    │   ├── explore_api.py                  # GUS BDL API variable discovery script
    │   └── etl.py                          # Automated API extraction & transformation pipeline
    ├── app.py                              # Streamlit interactive dashboard
    ├── requirements.txt                    # Python dependencies
    └── README.md

## How to Run Locally

1. Clone the repository and navigate to the project directory:

   git clone <your-repo-url></your>
   cd gus-socioeconomic-dashboard
2. Create and activate a virtual environment:

   python3 -m venv venv
   source venv/bin/activate
3. Install dependencies and run the Streamlit app:

   pip install -r requirements.txt
   streamlit run app.py
