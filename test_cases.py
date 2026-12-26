# Step 4: test the real app pages with different students.
# Run with:  python test_cases.py   (writes TEST_RESULTS.md)

from streamlit.testing.v1 import AppTest

# name, age, fees paid, owes money, scholarship, enrolled, exams, passed, marks %, expected
CASES = [
    ("Strong student", 18, True, False, True, 6, 6, 6, 75.0, "Low"),
    ("Average student", 19, True, False, False, 6, 8, 5, 60.0, "Low"),
    ("Passed about half", 20, True, False, False, 6, 9, 3, 55.0, "Medium or High"),
    ("Failed everything", 20, True, False, False, 6, 8, 0, 0.0, "High"),
    ("Older, unpaid fees, few passes", 35, False, True, False, 6, 8, 2, 52.5, "High"),
    ("Good grades but unpaid fees", 19, False, True, False, 6, 7, 6, 70.0, "Higher than case 1"),
    ("Impossible: passed 9 of 6", 19, True, False, False, 6, 9, 9, 60.0, "Error message"),
    ("Impossible: grade with 0 passes", 19, True, False, False, 6, 6, 0, 70.0, "Error message"),
]

rows = ["| # | Case | Expected | App output |", "|---|---|---|---|"]
for i, (name, age, fees, debt, schol, enrolled, exams, passed, grade, expected) in enumerate(CASES, 1):
    app = AppTest.from_file("views/predict.py", default_timeout=60).run()
    numbers = {box.label: box for box in app.number_input}
    numbers["Age when enrolled"].set_value(age)
    numbers["Subjects enrolled"].set_value(enrolled)
    numbers["Exams taken"].set_value(exams)
    numbers["Subjects passed"].set_value(passed)
    numbers["Average marks (out of 100)"].set_value(grade)
    ticks = {box.label: box for box in app.checkbox}
    ticks["Tuition fees are up to date"].set_value(fees)
    ticks["Owes money to the university"].set_value(debt)
    ticks["Has a scholarship"].set_value(schol)
    app.button[0].click().run()
    assert not app.exception
    output = [m.value for m in [*app.success, *app.warning, *app.error]]
    rows.append(f"| {i} | {name} | {expected} | {' '.join(output)} |")

# Last case: upload a whole file
app = AppTest.from_file("views/class_upload.py", default_timeout=60).run()
with open("results/sample_students.csv", "rb") as f:
    app.file_uploader[0].upload("sample_students.csv", f.read(), "text/csv").run()
assert not app.exception
counts = ", ".join(f"{m.label}: {m.value}" for m in app.metric)
rows.append(f"| {len(CASES) + 1} | CSV with 20 students | All 20 scored | {counts} |")

text = "# Test results\n\nEach case was typed into the real app.\n\n"
with open("TEST_RESULTS.md", "w") as f:
    f.write(text + "\n".join(rows) + "\n")
print("\n".join(rows))
