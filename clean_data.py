# Step 1: check and clean the raw data.
# Run with:  python clean_data.py

import pandas as pd
from helpers import FIELDS, LIMITS

log = []  # every check is saved here and shown in the app


def add_to_log(check, found, action, rows_left):
    log.append({"Check": check, "What we found": found, "What we did": action,
                "Rows left": rows_left})


# ---------- 1. Load ----------
df = pd.read_csv("data/data.csv", sep=";")
add_to_log("Load raw file", f"{df.shape[0]} rows, {df.shape[1]} columns", "Nothing yet", len(df))

# ---------- 2. Column names ----------
bad_names = [c for c in df.columns if c != c.strip()]
df.columns = df.columns.str.strip()
add_to_log("Column names", f"{len(bad_names)} name with a hidden tab character",
           "Removed the extra character", len(df))

# ---------- 3. Missing values ----------
missing = int(df.isna().sum().sum())
df = df.dropna()
add_to_log("Empty cells", f"{missing} empty cells", "Nothing to fix" if missing == 0 else "Removed", len(df))

# ---------- 4. Duplicate rows ----------
duplicates = int(df.duplicated().sum())
df = df.drop_duplicates()
add_to_log("Duplicate rows", f"{duplicates} duplicates",
           "Nothing to fix" if duplicates == 0 else "Removed", len(df))

# ---------- 5. Keep only the columns we need, with short names ----------
columns = {
    "Course": "course",
    "Age at enrollment": "age",
    "Admission grade": "admission_grade",
    "Previous qualification (grade)": "previous_grade",
    "Tuition fees up to date": "fees_paid",
    "Debtor": "debtor",
    "Scholarship holder": "scholarship",
    "Curricular units 1st sem (enrolled)": "subjects_enrolled",
    "Curricular units 1st sem (evaluations)": "exams_taken",
    "Curricular units 1st sem (approved)": "subjects_passed",
    "Curricular units 1st sem (grade)": "average_grade",
    "Target": "outcome",
}
df = df[list(columns)].rename(columns=columns)
add_to_log("Choose columns", "36 features, many not suitable", "Kept 10 features, the course and the outcome", len(df))

# ---------- 6. Turn Portuguese grades into percentages ----------
# In Portugal, subject grades are out of 20 and entry grades are out of 200.
df["average_grade"] = (df["average_grade"] / 20 * 100).round(1)
df["admission_grade"] = (df["admission_grade"] / 200 * 100).round(1)
df["previous_grade"] = (df["previous_grade"] / 200 * 100).round(1)
add_to_log("Grade scales", "Portuguese grades, out of 20 and out of 200",
           "Changed all of them to percentages", len(df))

# ---------- 7. Categories: is every label one we know? ----------
bad = (~df["course"].isin(FIELDS)
       | ~df["outcome"].isin(["Dropout", "Enrolled", "Graduate"])
       | ~df[["fees_paid", "debtor", "scholarship"]].isin([0, 1]).all(axis=1))
df = df[~bad]
add_to_log("Category labels", f"{bad.sum()} unknown course, outcome or yes/no labels",
           "Nothing to fix" if bad.sum() == 0 else "Removed", len(df))

# Group the 17 Portuguese courses into fields that also exist in Pakistan
df["field"] = df["course"].map(FIELDS)
add_to_log("Group courses", f"{df['course'].nunique()} Portuguese courses",
           f"Grouped into {df['field'].nunique()} fields, for charts only", len(df))

# ---------- 8. Hidden missing data ----------
# These students have 0 subjects, 0 exams and grade 0, but many of them graduated.
# So the zeros mean "not recorded", not "failed".
hidden = df["subjects_enrolled"] == 0
graduated = (df[hidden]["outcome"] == "Graduate").sum()
df = df[~hidden]
add_to_log("Hidden missing data",
           f"{hidden.sum()} students with 0 subjects, yet {graduated} of them graduated",
           "Removed, because the zeros mean 'not recorded'", len(df))

# ---------- 9. Values that are out of range or impossible ----------
bad = pd.Series(False, index=df.index)
for column, (low, high) in LIMITS.items():
    bad = bad | ~df[column].between(low, high)
bad = bad | (df["subjects_passed"] > df["subjects_enrolled"])
bad = bad | (df["subjects_passed"] > df["exams_taken"])
bad = bad | ((df["subjects_passed"] == 0) != (df["average_grade"] == 0))
df = df[~bad]
add_to_log("Impossible values", f"{bad.sum()} rows, such as passing more subjects than taken",
           "Nothing to fix" if bad.sum() == 0 else "Removed", len(df))

# ---------- 10. Unusual values (outliers) ----------
older = int((df["age"] > 40).sum())
add_to_log("Unusual values", f"For example, {older} students were older than 40",
           "Kept, because they are real students", len(df))

# ---------- 11. Target ----------
df["dropout"] = (df["outcome"] == "Dropout").astype(int)
add_to_log("Make the target", "3 outcomes: Dropout, Enrolled, Graduate",
           "Dropout = 1, the other two = 0", len(df))

df = df.drop(columns="course")
df.to_csv("data/clean_data.csv", index=False)
log = pd.DataFrame(log)
log.to_csv("results/cleaning_log.csv", index=False)
print(log.to_string(index=False))
