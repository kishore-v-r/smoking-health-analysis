# Power BI 4-page layout (open Power BI Desktop > Get Data > data/smoking_health_cleaned.csv)
Theme: teal #0E7C7B, Current=#C0392B, Former=#E67E22, Never=#1E8449. Slicers on every page: Age Group, Gender, Smoking Status, Health Condition.
1. Overview Dashboard — KPI cards (Total Patients, Current Smoker %, Avg Cigarettes/Day, Avg Years Smoking, Avg BMI, Avg Cholesterol, Avg BP, Avg Risk Score, Most Common Condition), donut Smoking Status, bar Health Indicators by Status.
2. Smoking Patterns — stacked column Smoking Status by Age Group, bar by Gender/Region, histogram Cigarettes/Day, table Smoking Category.
3. Health Impact — bar Top Conditions (Current Smokers), stacked Risk Band by Status, scatter Years Smoking vs Cholesterol, diagnosed-organ bar, matrix Status x indicators.
4. Key Insights & Recommendations — text boxes from README insights + KPI cards.
Note: .pbix must be saved from Power BI Desktop (Windows); this repo ships cleaned data + Power Query M + DAX + layout + interactive dashboard.html + chart screenshots so the dashboard is fully reproducible. Provided CSV lacks Blood Sugar/Lung Capacity/Medical Expenses — heart-rate/organ analysis substituted, nothing fabricated.
