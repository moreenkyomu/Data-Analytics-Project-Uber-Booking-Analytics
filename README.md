# Uber Booking Analytics — Group 2

## 1. Project Information

**Institution:** Georgian College  
**Program:** Big Data Analytics  
**Course:** BDAT1004 — Data Analytics Programming  
**Project:** Final Group Project  
**Group:** 2  
**Team Members:**
- Moreen Kyomuhendo
- Kate Averina

**Date:** December 2026

## 2. Project Overview

This project presents an interactive Python-based web application developed using Streamlit to analyze Uber ride bookings in 2024.

The application evaluates operational performance, identifies cancellation patterns, analyzes booking value, and explores potential business improvement opportunities through interactive scenario analysis.

### Research Question

How do unsuccessful bookings affect Uber's operational performance and potential booking value, and which vehicle categories present the greatest opportunities for improvement?

## 3. Dataset Description

- **Dataset:** Uber Ride Analytics Dataset 2024
- **Source:** Kaggle
- **Period:** January–December 2024
- **Original Records:** 150,000
- **Original Variables:** 21
- **Removed Duplicate Booking IDs:** 1,233
- **Cleaned Records:** 148,767
- **Data Retention Rate:** 99.18%

Dataset source:

https://www.kaggle.com/datasets/yashdevladdha/uber-data-analytics-dashboard

The dataset contains information about booking statuses, vehicle types, pickup and drop-off locations, cancellation reasons, booking values, ride distances, payment methods, and customer and driver ratings.

## 4. Application Features

### Page 1 — Booking Performance & Cancellation Analysis

- Data validation and cleaning summary
- Operational performance KPIs
- Booking status distribution
- Monthly booking volume and completion rate
- Unsuccessful bookings by vehicle type
- Top 10 pickup locations
- Payment method distribution
- Hourly booking demand
- Customer and driver cancellation reasons
- Incomplete ride reasons
- Dynamic Key Insights
- Dynamic Business Recommendations
- Supporting data and CSV export

### Page 2 — Booking Value & Opportunities

- Booking value KPIs
- Interactive cancellation reduction scenario analysis
- Completed booking value by vehicle type
- Estimated booking value opportunity by vehicle type
- Ride distance and booking value analysis
- Pearson correlation analysis
- Dynamic Key Insights
- Dynamic Business Recommendations

### Interactive Controls

- Global booking date range filter
- Global vehicle type filter
- Global pickup location filter
- Reset Filters button
- Local booking status filter
- Count and percentage display options
- Cancellation reduction slider (0–100%)

Global filters are shared across both analytical pages. KPIs, visualizations, insights, and recommendations are dynamically updated according to the selected data.

## 5. Technologies and Libraries

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Interactive web application |
| Pandas | Data processing and analysis |
| NumPy | Numerical calculations |
| Plotly | Interactive data visualization |
| OpenPyXL | Excel dataset loading |

## 6. Project Structure

| File | Description |
|---|---|
| app.py | Main application, navigation, global filters and shared data management |
| data_processing.py | Dataset loading, cleaning and transformation |
| booking_performance.py | Operational performance and cancellation analysis |
| booking_value.py | Booking value and scenario analysis |
| insights.py | Dynamic operational insights |
| recommendations.py | Dynamic operational recommendations |
| value_insights.py | Dynamic booking value insights |
| value_recommendations.py | Dynamic booking value recommendations |
| style_config.py | Shared dashboard color configuration |
| validation.py | Independent validation of analytical calculations |
| requirements.txt | Required Python libraries |
| README.md | Project documentation and installation instructions |
| Dataset_FinalProject_Group2.xlsx | Source dataset |

## 7. Installation and Execution

### Prerequisites

Python 3.13 is recommended, as the application was developed and tested using this Python version.

### Step 1 — Prepare the Project Folder

Ensure that all project files and the Excel dataset are stored in the same folder.

The dataset must be named:

`Dataset_FinalProject_Group2.xlsx`

### Step 2 — Open a Terminal

Open a terminal or command prompt in the project folder.

### Step 3 — Install Required Libraries

Run the following command:

`python -m pip install -r requirements.txt`

### Step 4 — Launch the Application

Run:

`python -m streamlit run app.py`

### Step 5 — Access the Dashboard

The application should open automatically in the default web browser.

If it does not, open:

http://localhost:8501

The dataset is loaded automatically. No manual file upload is required.

## 8. Data Cleaning and Validation

The following data preparation procedures are implemented:

- Standardization of column names.
- Removal of unnecessary whitespace and quotation marks from text values.
- Identification and removal of repeated booking IDs.
- Retention of the first occurrence of each booking ID in the original dataset.
- Conversion of date, time, and numeric variables.
- Creation of additional analytical variables.
- Preservation of missing values where appropriate.
- Validation of record counts, remaining duplicate IDs, invalid dates, and missing values.

The original Excel dataset remains unchanged.

## 9. Scenario Analysis Methodology

The application estimates potential additional booking value associated with a hypothetical reduction in customer and driver cancellations.

The estimated opportunity for each vehicle category is calculated as:

**Estimated Opportunity = Cancelled Bookings × Cancellation Reduction Rate × Average Completed Booking Value**

The total estimated opportunity is calculated across vehicle categories when the required estimates are available.

The model assumes that the specified proportion of reduced cancellations could be converted into completed bookings at the observed average booking value for the corresponding vehicle category.

If the required average booking value is unavailable for a vehicle category with cancellations under a positive reduction scenario, the application displays a warning and reports the total estimated opportunity as unavailable.

## 10. Analytical Limitations

- Booking value does not represent profit or net revenue.
- Estimated booking value opportunity is hypothetical and does not represent actual lost revenue.
- Retaining the first occurrence of a repeated booking ID is a data cleaning assumption and does not guarantee that the retained record is the correct one.
- Missing values may depend on booking status and are not automatically replaced with zero.
- Currency and ride distance measurement units have not been independently confirmed.
- Correlation does not imply causation.
- A minimum of 30 valid observations is used as an application-specific threshold for correlation interpretation.
- The scenario analysis does not account for implementation costs, driver capacity, customer behavior, or other operational constraints.
- Business recommendations are based on descriptive analytical findings and require further validation before implementation.

## 11. Application Validation

The application was reviewed and tested for:

- Data cleaning and record count accuracy
- KPI calculation accuracy
- Interactive filtering
- Navigation between analytical pages
- Scenario analysis
- Empty and limited data selections
- Dynamic insights and recommendations
- CSV data export

Independent analytical calculations are provided in `validation.py`.

## 12. Conclusion

The application provides an interactive analytical environment for evaluating Uber booking performance, identifying operational challenges, and exploring potential booking value improvement opportunities.

By combining operational analysis, scenario modeling, dynamic insights, and business recommendations, the project supports data-driven business decision-making.