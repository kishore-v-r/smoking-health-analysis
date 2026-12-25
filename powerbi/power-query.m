// Power Query cleaning steps (Home > Transform Data)
let
    Source = Csv.Document(File.Contents("Smoking_Health_Analysis.csv"),[Delimiter=",",Encoding=65001,QuoteStyle=QuoteStyle.None]),
    Promoted = Table.PromoteHeaders(Source,[PromoteAllScalars=true]),
    Types = Table.TransformColumnTypes(Promoted,{{"Patient_ID",type text},{"Age",Int64.Type},{"Gender",type text},
      {"Region",type text},{"Diagnosis_Date",type date},{"Smoking_Status",type text},{"Cigarettes_Per_Day",Int64.Type},
      {"Years_Smoking",Int64.Type},{"Diagnosed_Organ",type text},{"Health_Condition",type text},
      {"Total_Cholesterol_mg_dL",Int64.Type},{"Systolic_BP_mmHg",Int64.Type},{"Diastolic_BP_mmHg",Int64.Type},
      {"BMI",type number},{"Resting_Heart_Rate_bpm",Int64.Type}}),
    Trimmed = Table.TransformColumns(Types,{{"Gender",Text.Trim},{"Smoking_Status",Text.Trim},{"Health_Condition",Text.Trim}}),
    Deduped = Table.Distinct(Trimmed,{"Patient_ID"}),
    NoBlanks = Table.SelectRows(Deduped, each [Patient_ID]<>null and [Patient_ID]<>"")
in NoBlanks
