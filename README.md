# India Air Quality Explorer

An exploratory data analysis and interactive dashboard project analysing historical Air Quality Index (AQI) patterns across selected Indian cities from 2015 to 2020.

The project explores differences between cities, yearly and seasonal patterns, pollutant relationships, AQI categories, and periods with unusually high AQI values.

## Project Goals

- Compare air quality across selected Indian cities.
- Explore yearly, monthly, and seasonal AQI patterns.
- Examine how major pollutants relate to AQI.
- Identify periods with unusually high recorded AQI values.
- Present findings in an interactive Streamlit dashboard.

## Selected Cities

- Bengaluru
- Chennai
- Delhi
- Hyderabad
- Lucknow

## Key Findings

- The analysis includes 9,566 records with available AQI values across the five selected cities.
- The overall median AQI was 119. The middle 50% of AQI values fell between 83 and 207.
- Delhi had the highest typical AQI, followed by Lucknow. Bengaluru had the lowest typical AQI.
- Delhi and Lucknow showed the strongest seasonal pattern, with higher AQI during Winter and Post-Monsoon.
- PM2.5 had a strong positive relationship with AQI, with a correlation of 0.895.
- Satisfactory and Moderate were the most common AQI categories, making up about 71% of available AQI records.
- Delhi in November 2016 had the highest number of recorded AQI values above 500, with 10 days above this level.

## Dashboard Features

The Streamlit dashboard includes:

- City, year, and date-range filters
- AQI summary metrics
- AQI category distribution
- City comparison and yearly AQI trends
- Monthly and seasonal AQI patterns
- Pollutant correlation comparison
- Interactive pollutant selection for PM2.5, PM10, NO2, and SO2
- High-AQI period analysis
- Scrollable filtered data explorer
- CSV download for filtered data

## Project Structure

```text
AQI-EDA/
│
├── data/
│   ├── raw/
│   │   └── city_day.csv
│   └── processed/
│       └── city_day_cleaned.csv
│
├── notebooks/
│   ├── 01_aqi_eda.ipynb
│   └── 02_aqi_analysis_visualisation.ipynb
│
├── dashboard/
│   ├── app.py
│   └── README.md
│
├── requirements.txt
└── README.md
```

## Dataset

This project uses the city-level daily air-quality dataset from Kaggle:

[Air Quality Data in India - Rohan Rao](https://www.kaggle.com/datasets/rohanrao/air-quality-data-in-india)

The analysis uses `city_day.csv`, which contains daily pollutant measurements, AQI values, and AQI categories.

## Analysis Process

### 1. Data Preparation

- Checked data types, missing values, duplicates, and date coverage.
- Converted the date column to datetime format.
- Created Year, Month, Month Name, and Season fields.
- Selected cities with more reliable AQI coverage.
- Retained missing values rather than replacing them with zero.
- Flagged AQI values above 500 for separate investigation.

### 2. Exploratory Analysis and Visualisation

- Analysed the overall AQI distribution.
- Compared typical AQI across cities.
- Explored yearly, monthly, and seasonal AQI patterns.
- Examined AQI category distribution.
- Compared AQI relationships with PM2.5, PM10, NO2, and SO2.
- Identified city-months with repeated AQI values above 500.

### 3. Interactive Dashboard

The Streamlit dashboard allows users to filter the data and explore charts interactively.

## How to Run Locally

1. Clone the repository:

```bash
git clone https://github.com/zainabK06/AQI-EDA.git
cd AQI-EDA
```

2. Install the required packages:

```bash
python -m pip install -r requirements.txt
```

3. Make sure the processed dataset is saved here:

```text
data/processed/city_day_cleaned.csv
```

4. Run the dashboard:

```bash
python -m streamlit run dashboard/app.py
```

## Technologies Used

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Plotly
- Streamlit
- Jupyter Notebook

## Limitations

- The analysis covers only five selected cities and should not be treated as representative of all Indian cities.
- 2020 is a partial year, so comparisons involving 2020 should be interpreted carefully.
- Rows without AQI values are excluded from AQI-focused analysis.
- Pollutant availability differs, especially for PM10, which has more missing values.
- AQI values above 500 were retained as unusual observations, but the dataset cannot confirm their original measurements or explain their cause.
- Correlation shows association, not causation.

## Future Improvements

- Deploy the dashboard using Streamlit Community Cloud.
- Add dashboard screenshots to this README.
- Add more cities when reliable AQI coverage is available.
- Include weather data to explore possible relationships with AQI patterns.
- Add more interactive comparison options and time-based filters.
