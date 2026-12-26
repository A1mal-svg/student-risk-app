import pandas as pd
import streamlit as st
from helpers import COLUMNS, check_students, risk_level, risk_score

st.title("Check a whole class")
st.write("Upload a CSV with one student per row. Download the sample to see the columns. "
         "Marks are out of 100.")
st.caption("You can add extra columns, such as name or degree. They are shown but not used in the score.")
with open("results/sample_students.csv") as f:
    st.download_button("Download sample CSV", f.read(), "sample_students.csv")
file = st.file_uploader("Your CSV file", type="csv")
if not file:
    st.stop()

try:
    data = pd.read_csv(file)
    problems = check_students(data)
except (ValueError, pd.errors.ParserError):
    problems = ["This file could not be read as a CSV."]
for problem in problems:
    st.error(problem)
if problems:
    st.stop()

data[COLUMNS] = data[COLUMNS].apply(pd.to_numeric)
scores = risk_score(data).round()
data.insert(0, "risk_score", scores)
data.insert(1, "risk_level", [risk_level(s) for s in scores])
data = data.sort_values("risk_score", ascending=False)

counts = data["risk_level"].value_counts()
boxes = st.columns(4)
boxes[0].metric("Students", len(data), border=True)
for box, name in zip(boxes[1:], ["High", "Medium", "Low"]):
    box.metric(f"{name} risk", int(counts.get(name, 0)), border=True)

show = st.multiselect("Show risk levels", ["High", "Medium", "Low"], ["High", "Medium", "Low"])
st.dataframe(
    data[data["risk_level"].isin(show)], hide_index=True,
    column_config={"risk_score": st.column_config.ProgressColumn(
        "risk_score", min_value=0, max_value=100, format="%.0f")})
st.download_button("Download results", data.to_csv(index=False), "results.csv")
