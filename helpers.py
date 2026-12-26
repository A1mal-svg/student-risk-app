# Things that several files need.

import json
import joblib
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# The Portuguese course codes in the data, grouped into fields of study
FIELDS = {
    9119: "Engineering and IT",        # Informatics Engineering
    33: "Engineering and IT",          # Biofuel Production Technologies
    9147: "Business",                  # Management
    9991: "Business",                  # Management (evening)
    9670: "Business",                  # Advertising and Marketing Management
    9254: "Business",                  # Tourism
    9500: "Health Sciences",           # Nursing
    9556: "Health Sciences",           # Oral Hygiene
    9003: "Agriculture and Veterinary",  # Agronomy
    9085: "Agriculture and Veterinary",  # Veterinary Nursing
    9130: "Agriculture and Veterinary",  # Equinculture
    9773: "Media and Design",          # Journalism and Communication
    9070: "Media and Design",          # Communication Design
    171: "Media and Design",           # Animation and Multimedia Design
    9238: "Social Sciences",           # Social Service
    8014: "Social Sciences",           # Social Service (evening)
    9853: "Education",                 # Basic Education
}

# Degrees taught in Pakistan. This is only a label: the score does not use it.
DEGREES = [
    "BS Computer Science",
    "BS Software Engineering",
    "BS Information Technology",
    "BS Artificial Intelligence / Data Science",
    "BE / BSc Electrical Engineering",
    "BE / BSc Mechanical Engineering",
    "BE / BSc Civil Engineering",
    "BBA",
    "BS Accounting and Finance",
    "BS Commerce",
    "BS Marketing",
    "BS Tourism and Hospitality",
    "MBBS",
    "BDS",
    "Pharm-D",
    "Doctor of Physical Therapy (DPT)",
    "BS Nursing",
    "BSc (Hons) Agriculture",
    "Doctor of Veterinary Medicine (DVM)",
    "BS Mass Communication / Media Studies",
    "Bachelor of Fine Arts / Design",
    "BS Sociology / Social Work",
    "BS Psychology",
    "BS International Relations / Political Science",
    "B.Ed",
    "BS Economics",
    "BS English / Urdu / Islamic Studies",
    "BS Physics / Chemistry / Mathematics",
    "BS Biology / Biotechnology",
    "LLB",
    "Other degree",
]
LABELS = {
    "age": "Age", "admission_grade": "Admission marks", "previous_grade": "Previous marks",
    "fees_paid": "Fees paid", "debtor": "Owes money", "scholarship": "Scholarship",
    "subjects_enrolled": "Subjects enrolled", "exams_taken": "Exams taken",
    "subjects_passed": "Subjects passed", "average_grade": "Average marks",
}
COLUMNS = list(LABELS)  # the 10 model inputs
# Lowest and highest value allowed in each column
LIMITS = {
    "age": (16, 80), "admission_grade": (0, 100), "previous_grade": (0, 100),
    "fees_paid": (0, 1), "debtor": (0, 1), "scholarship": (0, 1),
    "subjects_enrolled": (1, 30), "exams_taken": (0, 50),
    "subjects_passed": (0, 30), "average_grade": (0, 100),
}
BLUE, RED = "#257de0", "#ec4647"


@st.cache_resource
def load_model():
    return joblib.load("results/model.joblib")


@st.cache_data
def load_info():
    with open("results/info.json") as f:
        return json.load(f)


@st.cache_data
def load_clean_data():
    return pd.read_csv("data/clean_data.csv")


def risk_score(students):
    """Return the model's dropout score from 0 to 100 for each student."""
    return load_model().predict_proba(students[COLUMNS])[:, 1] * 100


def risk_level(score):
    if score >= 50:
        return "High"
    if score >= 30:
        return "Medium"
    return "Low"


def find_reasons(student):
    """Change one value at a time to a typical value and see how the score moves."""
    score = risk_score(student)[0]
    typical = load_info()["typical"]
    reasons = {}
    for column, label in LABELS.items():
        changed = student.copy()
        changed[column] = typical[column]
        reasons[label] = score - risk_score(changed)[0]
    reasons = pd.Series(reasons).sort_values(key=abs).tail(6)
    return reasons[reasons.abs() >= 0.5]  # hide inputs that made no real difference


def check_students(data):
    """Return a list of problems found in the student data."""
    missing = [c for c in COLUMNS if c not in data.columns]
    if missing:
        return ["Missing columns: " + ", ".join(missing)]
    if data.empty:
        return ["There are no students in the file."]
    numbers = data[COLUMNS].apply(pd.to_numeric, errors="coerce")
    if numbers.isna().any().any():
        return ["Some cells are empty or are not numbers."]
    problems = []
    for column, (low, high) in LIMITS.items():
        if not numbers[column].between(low, high).all():
            problems.append(f"{LABELS[column]} must be between {low} and {high}.")
    if (numbers["subjects_passed"] > numbers["subjects_enrolled"]).any():
        problems.append("Subjects passed cannot be more than subjects enrolled.")
    if (numbers["subjects_passed"] > numbers["exams_taken"]).any():
        problems.append("Subjects passed cannot be more than exams taken.")
    if ((numbers["subjects_passed"] == 0) != (numbers["average_grade"] == 0)).any():
        problems.append("Average marks must be 0 when no subjects were passed, "
                        "and above 0 otherwise.")
    return problems


def bar_chart(values, x_title, text, colors=BLUE, height=380):
    """Draw a horizontal bar chart from a pandas Series."""
    fig = go.Figure(go.Bar(x=values.values, y=values.index.astype(str), orientation="h",
                           marker_color=colors, text=text, textposition="outside",
                           cliponaxis=False, hovertemplate="%{y}: %{text}<extra></extra>"))
    fig.update_layout(height=height, margin=dict(l=10, r=60, t=10, b=40), bargap=0.35,
                      xaxis_title=x_title)
    fig.update_yaxes(type="category")
    st.plotly_chart(fig)
