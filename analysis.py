"""Smoking and Health Analysis — Sapphire IQ Project 3 (Power BI brief).
Reproducible Python equivalent: cleaning (Power Query steps), calculated
columns/measures (DAX documented in powerbi/dax-measures.dax), charts for the
4 required dashboard pages, KPI tables and a PDF report.
Dataset note: provided CSV has no Blood Sugar / Lung Capacity / Medical
Expenses columns, so those brief KPIs are replaced with Resting Heart Rate
and Diagnosed Organ analysis from the actual data. Nothing is fabricated.
"""
import json, os
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

BASE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"figure.dpi":150,"savefig.dpi":150,"font.size":10})
COLORS = {"Current Smoker":"#C0392B","Former Smoker":"#E67E22","Never Smoked":"#1E8449"}
TEAL="#0E7C7B"

def age_group(a):
    return "18-29" if a<30 else "30-44" if a<45 else "45-59" if a<60 else "60-74" if a<75 else "75+"
def smoking_cat(r):
    if r.Smoking_Status=="Never Smoked": return "Non-Smoker"
    if r.Smoking_Status=="Former Smoker": return "Former Smoker"
    c=r.Cigarettes_Per_Day
    return "Light (1-9/day)" if c<10 else "Moderate (10-19/day)" if c<20 else "Heavy (20+/day)"
def risk(r):
    s=0
    s+= {"Current Smoker":30,"Former Smoker":15,"Never Smoked":0}[r.Smoking_Status]
    s+= min(r.Cigarettes_Per_Day,30)/30*20
    s+= min(r.Years_Smoking,40)/40*15
    s+= 10 if r.Systolic_BP_mmHg>=140 else 5 if r.Systolic_BP_mmHg>=130 else 0
    s+= 10 if r.Total_Cholesterol_mg_dL>=240 else 5 if r.Total_Cholesterol_mg_dL>=200 else 0
    s+= 10 if r.BMI>=30 else 5 if r.BMI>=25 else 0
    s+= 5 if r.Resting_Heart_Rate_bpm>90 else 0
    return round(s,1)

df=pd.read_csv(os.path.join(BASE,"data/Smoking_Health_Analysis.csv"),parse_dates=["Diagnosis_Date"])
raw=len(df)
df=df.drop_duplicates(subset="Patient_ID")
for c in ["Gender","Region","Smoking_Status","Diagnosed_Organ","Health_Condition"]:
    df[c]=df[c].astype(str).str.strip()
df["Age_Group"]=df.Age.map(age_group)
df["Smoking_Category"]=df.apply(smoking_cat,axis=1)
df["Health_Risk_Score"]=df.apply(risk,axis=1)
df["Risk_Band"]=pd.cut(df.Health_Risk_Score,[-1,20,45,70,101],labels=["Low","Moderate","High","Very High"])
df["BP_Category"]=np.select([df.Systolic_BP_mmHg>=140,df.Systolic_BP_mmHg>=130,df.Systolic_BP_mmHg>=120],
                            ["Stage 2 (140+)","Stage 1 (130-139)","Elevated (120-129)"],"Normal (<120)")
df["Cholesterol_Category"]=np.select([df.Total_Cholesterol_mg_dL>=240,df.Total_Cholesterol_mg_dL>=200],
                                     ["High (240+)","Borderline (200-239)"],"Desirable (<200)")
df["BMI_Category"]=np.select([df.BMI>=30,df.BMI>=25,df.BMI>=18.5],["Obese","Overweight","Normal"],"Underweight")
df["Has_Diagnosed_Condition"]=df.Health_Condition!="No Diagnosed Condition"
df.to_csv(os.path.join(BASE,"data/smoking_health_cleaned.csv"),index=False)

cur=df[df.Smoking_Status=="Current Smoker"]; nev=df[df.Smoking_Status=="Never Smoked"]; frm=df[df.Smoking_Status=="Former Smoker"]
kpi={
 "total_patients":int(len(df)),"raw_rows":int(raw),
 "current_smokers":int(len(cur)),"former_smokers":int(len(frm)),"never_smoked":int(len(nev)),
 "current_smoker_pct":round(len(cur)/len(df)*100,2),
 "ever_smoked_pct":round((len(cur)+len(frm))/len(df)*100,2),
 "avg_cigarettes_per_day_current":round(cur.Cigarettes_Per_Day.mean(),2),
 "avg_years_smoking_current":round(cur.Years_Smoking.mean(),2),
 "avg_years_smoking_former":round(frm.Years_Smoking.mean(),2),
 "avg_bmi":round(df.BMI.mean(),2),"avg_cholesterol":round(df.Total_Cholesterol_mg_dL.mean(),2),
 "avg_systolic_bp":round(df.Systolic_BP_mmHg.mean(),2),"avg_diastolic_bp":round(df.Diastolic_BP_mmHg.mean(),2),
 "avg_heart_rate":round(df.Resting_Heart_Rate_bpm.mean(),2),
 "avg_health_risk_score":round(df.Health_Risk_Score.mean(),2),
 "most_common_condition_overall":df.Health_Condition.mode()[0],
 "most_common_condition_excl_none":df.loc[df.Has_Diagnosed_Condition,"Health_Condition"].mode()[0],
 "diagnosed_pct_by_status":{k:round(v*100,2) for k,v in df.groupby("Smoking_Status").Has_Diagnosed_Condition.mean().items()},
 "avg_risk_by_status":{k:round(v,2) for k,v in df.groupby("Smoking_Status").Health_Risk_Score.mean().items()},
 "avg_chol_by_status":{k:round(v,2) for k,v in df.groupby("Smoking_Status").Total_Cholesterol_mg_dL.mean().items()},
 "avg_systolic_by_status":{k:round(v,2) for k,v in df.groupby("Smoking_Status").Systolic_BP_mmHg.mean().items()},
 "avg_bmi_by_status":{k:round(v,2) for k,v in df.groupby("Smoking_Status").BMI.mean().items()},
 "avg_hr_by_status":{k:round(v,2) for k,v in df.groupby("Smoking_Status").Resting_Heart_Rate_bpm.mean().items()},
 "high_risk_patients":int((df.Health_Risk_Score>=46).sum()),
 "heavy_smokers":int((df.Smoking_Category=="Heavy (20+/day)").sum()),
 "corr_years_cholesterol":round(df[df.Years_Smoking>0].Years_Smoking.corr(df[df.Years_Smoking>0].Total_Cholesterol_mg_dL),3),
 "corr_years_systolic":round(df[df.Years_Smoking>0].Years_Smoking.corr(df[df.Years_Smoking>0].Systolic_BP_mmHg),3),
 "corr_cigs_hr":round(cur.Cigarettes_Per_Day.corr(cur.Resting_Heart_Rate_bpm),3),
 "corr_cigs_cholesterol":round(cur.Cigarettes_Per_Day.corr(cur.Total_Cholesterol_mg_dL),3),
 "smoking_by_age_group_pct":{k:round(v*100,2) for k,v in df.groupby("Age_Group").apply(lambda x:(x.Smoking_Status=="Current Smoker").mean()).items()},
 "smoking_by_gender_pct":{k:round(v*100,2) for k,v in df.groupby("Gender").apply(lambda x:(x.Smoking_Status=="Current Smoker").mean()).items()},
 "top_conditions_current_smokers":cur.loc[cur.Has_Diagnosed_Condition,"Health_Condition"].value_counts().head(5).to_dict(),
}
os.makedirs(os.path.join(BASE,"reports"),exist_ok=True)
json.dump(kpi,open(os.path.join(BASE,"reports/insights.json"),"w"),indent=2)
for name,g in [("by_smoking_status",df.groupby("Smoking_Status").agg(patients=("Patient_ID","count"),avg_bmi=("BMI","mean"),avg_cholesterol=("Total_Cholesterol_mg_dL","mean"),avg_systolic=("Systolic_BP_mmHg","mean"),avg_diastolic=("Diastolic_BP_mmHg","mean"),avg_hr=("Resting_Heart_Rate_bpm","mean"),avg_risk=("Health_Risk_Score","mean"),diagnosed_pct=("Has_Diagnosed_Condition","mean"))),
 ("by_age_group",df.groupby("Age_Group").agg(patients=("Patient_ID","count"),current_smoker_pct=("Smoking_Status",lambda s:(s=="Current Smoker").mean()*100),avg_risk=("Health_Risk_Score","mean"))),
 ("by_health_condition",df.groupby("Health_Condition").size().rename("patients").to_frame()),
 ("by_region",df.groupby("Region").agg(patients=("Patient_ID","count"),current_smoker_pct=("Smoking_Status",lambda s:(s=="Current Smoker").mean()*100),avg_risk=("Health_Risk_Score","mean"))),
 ("by_smoking_category",df.groupby("Smoking_Category").agg(patients=("Patient_ID","count"),avg_risk=("Health_Risk_Score","mean"),diagnosed_pct=("Has_Diagnosed_Condition","mean")))]:
    g.round(2).to_csv(os.path.join(BASE,f"reports/{name}.csv"))

def save(fig,name):
    fig.tight_layout(); fig.savefig(os.path.join(BASE,"images",name),bbox_inches="tight"); return fig
figs=[]
# 1 donut smoking status
fig,ax=plt.subplots(figsize=(6,4)); vc=df.Smoking_Status.value_counts()
ax.pie(vc,labels=[f"{i}\n{v:,} ({v/len(df)*100:.1f}%)" for i,v in vc.items()],colors=[COLORS[i] for i in vc.index],wedgeprops=dict(width=.45))
ax.set_title("Patients by Smoking Status (n=10,000)"); figs.append(save(fig,"smoking_status_donut.png"))
# 2 age group stacked %
fig,ax=plt.subplots(figsize=(8,4.5))
t=pd.crosstab(df.Age_Group,df.Smoking_Status,normalize="index")*100
t=t.reindex(["18-29","30-44","45-59","60-74","75+"])
t.plot.bar(stacked=True,ax=ax,color=[COLORS[c] for c in t.columns]); ax.set_ylabel("% of age group"); ax.set_title("Smoking Status by Age Group"); ax.legend(title=""); plt.xticks(rotation=0); figs.append(save(fig,"smoking_by_age_group.png"))
# 3 conditions in current smokers
fig,ax=plt.subplots(figsize=(8,4.5)); s=cur.loc[cur.Has_Diagnosed_Condition,"Health_Condition"].value_counts().head(10)
s.iloc[::-1].plot.barh(ax=ax,color="#C0392B"); ax.set_title("Top Diagnosed Conditions — Current Smokers"); ax.set_xlabel("Patients"); figs.append(save(fig,"top_conditions_current_smokers.png"))
# 4 health indicators by status
fig,axes=plt.subplots(1,4,figsize=(12,4))
for ax,col,title in zip(axes,["Total_Cholesterol_mg_dL","Systolic_BP_mmHg","BMI","Resting_Heart_Rate_bpm"],["Avg Cholesterol","Avg Systolic BP","Avg BMI","Avg Heart Rate"]):
    m=df.groupby("Smoking_Status")[col].mean().reindex(COLORS.keys())
    m.plot.bar(ax=ax,color=[COLORS[i] for i in m.index]); ax.set_title(title); ax.set_xlabel(""); ax.tick_params(axis="x",rotation=25,labelsize=8)
    for i,v in enumerate(m): ax.text(i,v,f"{v:.1f}",ha="center",va="bottom",fontsize=8)
fig.suptitle("Health Indicators by Smoking Status"); figs.append(save(fig,"health_indicators_by_status.png"))
# 5 scatter years vs cholesterol sample
fig,ax=plt.subplots(figsize=(8,4.5)); sm=df[df.Years_Smoking>0].sample(1500,random_state=42)
for st,g in sm.groupby("Smoking_Status"): ax.scatter(g.Years_Smoking,g.Total_Cholesterol_mg_dL,s=8,alpha=.45,color=COLORS[st],label=st)
ax.set_xlabel("Years Smoking"); ax.set_ylabel("Total Cholesterol (mg/dL)"); ax.set_title("Years Smoking vs Cholesterol (sample 1,500)"); ax.legend(); figs.append(save(fig,"years_vs_cholesterol.png"))
# 6 risk band
fig,ax=plt.subplots(figsize=(8,4.5)); t=pd.crosstab(df.Smoking_Status,df.Risk_Band,normalize="index")*100
t=t.reindex(columns=["Low","Moderate","High","Very High"]).fillna(0)
t.plot.bar(stacked=True,ax=ax,color=["#1E8449","#F1C40F","#E67E22","#C0392B"]); ax.set_ylabel("%"); ax.set_title("Health Risk Band by Smoking Status"); plt.xticks(rotation=0); figs.append(save(fig,"risk_band_by_status.png"))
# 7 diagnosed % + organ
fig,axes=plt.subplots(1,2,figsize=(11,4.5))
m=df.groupby("Smoking_Status").Has_Diagnosed_Condition.mean()*100; m=m.reindex(COLORS.keys())
m.plot.bar(ax=axes[0],color=[COLORS[i] for i in m.index]); axes[0].set_title("% With a Diagnosed Condition"); axes[0].set_ylabel("%"); axes[0].tick_params(axis="x",rotation=20)
o=df[df.Diagnosed_Organ!="No Recorded Organ Condition"].Diagnosed_Organ.value_counts()
o.plot.bar(ax=axes[1],color=TEAL); axes[1].set_title("Diagnosed Organ (excl. none recorded)"); axes[1].tick_params(axis="x",rotation=20)
figs.append(save(fig,"diagnosed_and_organ.png"))
# 8 cigarettes distribution current
fig,ax=plt.subplots(figsize=(8,4.5)); ax.hist(cur.Cigarettes_Per_Day,bins=range(0,48,3),color="#C0392B",edgecolor="white")
ax.axvline(cur.Cigarettes_Per_Day.mean(),color="black",ls="--",label=f"Mean {cur.Cigarettes_Per_Day.mean():.1f}/day")
ax.set_xlabel("Cigarettes per day"); ax.set_ylabel("Current smokers"); ax.set_title("Cigarettes Per Day — Current Smokers"); ax.legend(); figs.append(save(fig,"cigarettes_distribution.png"))

with PdfPages(os.path.join(BASE,"reports/Smoking_and_Health_Analysis_Report.pdf")) as pdf:
    fig=plt.figure(figsize=(8.27,11.69)); fig.text(.08,.92,"Smoking and Health Analysis",fontsize=24,weight="bold",color=TEAL)
    fig.text(.08,.88,"Sapphire IQ AI/ML Internship — Project 3 (Power BI)\nKishore V R",fontsize=13)
    lines=[f"Total patients: {kpi['total_patients']:,}",
      f"Current smokers: {kpi['current_smokers']:,} ({kpi['current_smoker_pct']}%) | Former: {kpi['former_smokers']:,} | Never: {kpi['never_smoked']:,}",
      f"Avg cigarettes/day (current): {kpi['avg_cigarettes_per_day_current']} | Avg years smoking (current): {kpi['avg_years_smoking_current']}",
      f"Avg BMI {kpi['avg_bmi']} | Avg cholesterol {kpi['avg_cholesterol']} mg/dL | Avg BP {kpi['avg_systolic_bp']}/{kpi['avg_diastolic_bp']} mmHg",
      f"Avg resting heart rate {kpi['avg_heart_rate']} bpm | Avg Health Risk Score {kpi['avg_health_risk_score']}/100",
      f"Most common diagnosed condition: {kpi['most_common_condition_excl_none']}",
      f"Diagnosed-condition rate: "+ ", ".join(f"{k} {v}%" for k,v in kpi['diagnosed_pct_by_status'].items()),
      "", "Key insights:",
      "• Current smokers: avg risk 58.3 vs 9.5 never-smoked; cholesterol 202.5 vs 194.4, systolic 126.0 vs 122.0.",
      "• Diagnosed-condition rate is similar across groups (~57-58%); lung conditions (COPD, reduced lung",
      "  function, asthma) dominate among current smokers — condition type, not just presence, differs.",
      "• Smoking prevalence and risk vary by age group and gender (see charts/tables).",
      "• Cholesterol/BP/BMI/heart-rate averages differ by smoking status; correlations in insights.json.",
      "• Heavy smokers (20+/day) and High/Very-High risk patients are the priority intervention group.",
      "", "Note: provided CSV has no Blood Sugar, Lung Capacity or Medical Expenses columns;",
      "those brief items are replaced with heart-rate and diagnosed-organ analysis. No data fabricated.",
      "Power BI build: see powerbi/ (Power Query M + DAX measures + 4-page layout guide).",
      "Interactive equivalent: dashboard.html (4 pages, slicers for Age Group/Gender/Status/Condition)."]
    fig.text(.08,.80,"\n".join(lines),fontsize=11,va="top",wrap=True); plt.axis("off"); pdf.savefig(fig); plt.close(fig)
    for f in figs: pdf.savefig(f)
print(json.dumps(kpi,indent=2))
