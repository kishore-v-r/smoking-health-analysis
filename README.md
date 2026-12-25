# Smoking and Health Analysis (Power BI)

Sapphire IQ AI/ML Internship — **Project 3** | Kishore V R

Interactive dashboard: open `dashboard.html` (4 pages + slicers for Age Group / Gender / Smoking Status / Health Condition). Power BI build files in `powerbi/` (Power Query M, DAX measures, 4-page layout). Report: `reports/Smoking_and_Health_Analysis_Report.pdf`.

## KPIs (10,000 patients)
| KPI | Value |
|---|---|
| Current / Former / Never smokers | 3,015 (30.15%) / 2,722 / 4,263 |
| Ever smoked | 57.37% |
| Avg cigarettes/day (current) | 17.11 |
| Avg years smoking (current / former) | 17.67 / 16.18 |
| Avg BMI | 26.53 |
| Avg cholesterol | 196.89 mg/dL |
| Avg blood pressure | 123.2 / 77.4 mmHg |
| Avg resting heart rate | 74.94 bpm |
| Avg Health Risk Score | 29.89 / 100 |
| Most common diagnosed condition | COPD |

## Key insights
- Health Risk Score by status: **Current 58.33, Former 30.41, Never 9.45**. High/Very-High risk patients: **2,776**; heavy smokers (20+/day): **1,039** — priority intervention group.
- Current smokers vs never-smoked: cholesterol **202.5 vs 194.4** mg/dL, systolic BP **126.0 vs 122.0**, heart rate **77.0 vs 74.0** bpm; BMI similar (26.6 vs 26.5).
- Top conditions among current smokers: **COPD 217, Reduced Lung Function 200, Asthma 170**, Coronary Artery Disease 169, Hypertension 156.
- Diagnosed-condition rate is similar across groups (~57–58%) — the *type* of condition differs; lung conditions dominate among smokers.
- Current-smoker share is fairly even across age groups (28.6–31.4%) and Male/Female (~30.2–30.3%).
- Correlations are weak: years smoking vs systolic BP r=0.157, vs cholesterol r=0.083 — smoking status/risk score separates patients more clearly than duration alone in this dataset.

## Recommendations
Cessation support targeted at heavy + high-risk patients; BP/cholesterol screening for current & former smokers; lung-function follow-up where COPD/asthma is recorded.

## Method
Power Query cleaning (types, trim, dedupe on Patient_ID — 10,000 rows, 0 duplicates/blanks), calculated columns Age Group / Smoking Category / Health Risk Score (formula in `powerbi/dax-measures.dax`), DAX KPI measures, 4 dashboard pages: Overview, Smoking Patterns, Health Impact, Insights & Recommendations.

**Dataset note:** the provided CSV has no Blood Sugar, Lung Capacity or Medical Expenses columns, so those brief items are replaced with resting-heart-rate and diagnosed-organ analysis. No data was fabricated. `.pbix` is saved from Power BI Desktop (Windows); cleaned data + M + DAX + layout + interactive HTML + screenshots make the dashboard fully reproducible.

## Run
```bash
pip install -r requirements.txt && python analysis.py
```

![Smoking status](images/smoking_status_donut.png)
![Health indicators](images/health_indicators_by_status.png)
![Top conditions](images/top_conditions_current_smokers.png)
![Risk band](images/risk_band_by_status.png)
