import pandas as pd
import streamlit as st
from helpers import (BLUE, COLUMNS, DEGREES, RED, bar_chart, check_students,
                     find_reasons, risk_level, risk_score)

st.title("Check one student")
left, right = st.columns([2, 3], gap="large")

with left, st.form("student"):
    degree = st.selectbox("Degree (label only, not used in the score)", DEGREES)
    a, b = st.columns(2)
    with a:
        st.markdown("**First semester**")
        enrolled = st.number_input("Subjects enrolled", 1, 30, 6)
        exams = st.number_input("Exams taken", 0, 50, 8)
        passed = st.number_input("Subjects passed", 0, 30, 5)
        grade = st.number_input("Average marks (out of 100)", 0.0, 100.0, 60.0, 1.0,
                                help="Average of passed subjects. Use 0 if none were passed.")
    with b:
        st.markdown("**Background**")
        age = st.number_input("Age when enrolled", 16, 80, 19)
        admission = st.number_input("Admission marks (out of 100)", 0.0, 100.0, 62.5, 1.0,
                                    help="Marks used for university entry.")
        previous = st.number_input("Previous marks (out of 100)", 0.0, 100.0, 65.0, 1.0,
                                   help="Marks in the qualification before university, such as FSc or A levels.")
    fees = st.checkbox("Tuition fees are up to date", value=True)
    debtor = st.checkbox("Owes money to the university")
    scholarship = st.checkbox("Has a scholarship")
    clicked = st.form_submit_button("Predict risk", type="primary", width="stretch")

with right:
    if not clicked:
        st.info("Fill in the form and press **Predict risk**.")
        st.stop()

    student = pd.DataFrame([[age, admission, previous, int(fees), int(debtor),
                             int(scholarship), enrolled, exams, passed, grade]], columns=COLUMNS)
    problems = check_students(student)
    for problem in problems:
        st.error(problem)
    if problems:
        st.stop()

    score = round(risk_score(student)[0])
    level = risk_level(score)
    message = f"**{level} risk**: score {score} out of 100"
    {"High": st.error, "Medium": st.warning, "Low": st.success}[level](message)
    st.progress(score)
    st.caption(f"Degree: {degree}")
    st.caption("Low: under 30. Medium: 30 to 49. High: 50 or more.")

    st.subheader("What affected this score")
    reasons = find_reasons(student)
    if reasons.empty:
        st.write("Nothing stands out. This student is close to typical.")
    else:
        bar_chart(reasons, "Points added to (+) or taken off (-) the score",
                  [f"{v:+.0f}" for v in reasons], [RED if v > 0 else BLUE for v in reasons],
                  110 + 40 * len(reasons))
    st.caption("Compared with a typical student who did not drop out. This shows how the model "
               "behaves, not the cause of dropping out.")

    st.subheader("Ideas for support")
    ideas = []
    if passed < enrolled:
        ideas.append("Offer tutoring for the subjects that were not passed.")
    if not fees or debtor:
        ideas.append("Talk about a payment plan or financial aid.")
    if exams < enrolled:
        ideas.append("Ask why some exams were not taken.")
    for idea in ideas or ["No clear concern in these details. Keep in normal contact."]:
        st.write("- " + idea)
    st.caption("These ideas are simple rules, not model output. The score can be wrong, "
               "so use it to start a conversation and not to decide anything.")
