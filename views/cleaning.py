import pandas as pd
import streamlit as st
from helpers import load_clean_data

raw = pd.read_csv("data/data.csv", sep=";")
raw.columns = raw.columns.str.strip()
clean = load_clean_data()
log = pd.read_csv("results/cleaning_log.csv")

st.title("Data cleaning")
st.write("The dataset's authors had already done some cleaning before publishing it. "
         "We checked it again ourselves, and found one problem that was still there.")

boxes = st.columns(4)
boxes[0].metric("Rows before", f"{len(raw):,}", border=True)
boxes[1].metric("Rows after", f"{len(clean):,}", border=True)
boxes[2].metric("Rows removed", f"{len(raw) - len(clean):,}", border=True)
boxes[3].metric("Features used", "10 of 36", border=True)

st.subheader("Every check, in order")
st.dataframe(log, hide_index=True, height="content")

st.subheader("The problem we found")
hidden = raw[raw["Curricular units 1st sem (enrolled)"] == 0]
graduated = (hidden["Target"] == "Graduate").sum()
st.warning(f"**{len(hidden)} students had 0 subjects, 0 exams and a grade of 0, but {graduated} of "
           "them graduated.** Nobody can graduate without taking subjects, so these zeros mean "
           "'not recorded'. All of them were in one course, Animation and Multimedia Design. "
           "An empty-cell check cannot see this, because 0 looks like a normal number.")
example = hidden[["Course", "Curricular units 1st sem (enrolled)",
                  "Curricular units 1st sem (evaluations)", "Curricular units 1st sem (approved)",
                  "Curricular units 1st sem (grade)", "Target"]].head(5)
example.columns = ["Course code", "Enrolled", "Exams", "Passed", "Grade", "Outcome"]
st.dataframe(example, hide_index=True)

st.subheader("Why we kept 10 features and left out 26")
st.table(pd.DataFrame([
    ["Age, admission marks, previous marks", "Kept", "Known when the student joins"],
    ["Fees paid, owes money, scholarship", "Kept", "Money problems can lead to leaving"],
    ["1st semester: enrolled, exams, passed, marks", "Kept", "Best early sign of trouble"],
    ["Course", "Left out",
     "Portuguese courses would bias scores for Pakistani students. It is used only in the charts"],
    ["All 2nd semester columns", "Left out", "Too late for an early warning"],
    ["Gender, nationality, marital status, special needs, parents' education and jobs",
     "Left out", "Unfair to judge a student on these"],
    ["Unemployment, inflation, GDP", "Left out", "About the country, not the student"],
    ["Application details, displaced, day or evening, previous qualification type, "
     "credited subjects and subjects without exams", "Left out",
     "Hard for a user to fill in, or repeats another column"],
], columns=["Columns", "Decision", "Reason"]).set_index("Columns"))

with st.expander("See the clean data"):
    st.dataframe(clean, hide_index=True)
