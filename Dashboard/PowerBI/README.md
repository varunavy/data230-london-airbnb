# London Airbnb – Power BI Dashboard

## Project Information
- Course: DATA 230 – Data Visualization
- University: San José State University
- Team: Group 5
- Dataset: London Airbnb, June 2026

## Project Objective
Identify factors associated with highly rated Airbnb listings and translate exploratory analysis and machine learning results into actionable business insights.

## Dashboard Overview

### Page 1 – Explore Listings
- Six KPI cards and six exploratory visualizations.
- Analysis of 70,708 rated listings.
- Top-rated listing threshold: rating >= 4.8.
- London-wide benchmark: 56.1%.
- Interactive borough, room type, host type and property type filters.
- Dynamic Top N borough ranking (5, 10, 15 and 20).
- Conditional formatting, custom tooltips and reset functionality.

### Page 2 – ML Insights
Six machine learning visualizations organized into five interactive views:
- Overview: Prediction deciles and grouped feature importance.
- Model: Model performance comparison.
- Drivers: Permutation feature importance and Feature Role filtering.
- Agreement: Predicted versus actual mean ratings.
- Threshold: Confusion matrix and classification metrics.

## Machine Learning Results
| Metric | Value |
|---|---:|
| Final model | Gradient Boosting |
| Held-out test listings | 14,142 |
| Test R-squared | 0.2061 |
| Test RMSE | 0.4283 |
| Test MAE | 0.2542 |
| ROC-AUC | 0.704 |
| Precision | 71.9% |
| Recall | 62.8% |

## Business Insights
- Single-listing hosts exhibit higher top-rating rates than hosts with large portfolios.
- Availability, booking rules, pricing and amenities are important areas for further investigation.
- The model is more suitable for ranking and prioritization than exact individual rating prediction.
- Feature importance indicates predictive contribution, not causation.

## How to Use
1. Download London_Airbnb_Dashboard_Final_Group5.pbix.
2. Open the file using Microsoft Power BI Desktop.
3. Use Explore listings for interactive exploratory analysis.
4. Navigate to ML insights to explore model results.
5. Use Ctrl + Click on navigation buttons in Power BI Desktop edit mode.

## Data and Refresh
The PBIX contains an embedded imported data model. Original CSV files are not required for viewing the saved dashboard.

To refresh the data, update the CSV source paths in Power Query to match your local environment.

Machine learning results use a fixed held-out test set and are independent of the exploratory dashboard filters.

## Tools and Technologies
- Microsoft Power BI Desktop
- DAX
- Power Query
- Deneb / Vega-Lite
- Python-generated machine learning results

## Limitations
- Exploratory associations do not establish causation.
- Individual rating predictions have limited accuracy.
- Missing values and small sample sizes should be considered when interpreting results.

Developed as part of the DATA 230 Group 5 Final Project.
