import pandas as pd
import streamlit as st
from helpers import bar_chart, load_clean_data, load_info

df = load_clean_data()
info = load_info()
results = pd.read_csv("results/results.csv").set_index("Model").loc[info["best_model"]]

st.title("🎓 Student Academic Risk Predictor")
st.write("Many students leave university without finishing, and staff often notice too late. "
         "This app uses first-semester results to spot students who may need help early.")

boxes = st.columns(4)
boxes[0].metric("Students", f"{len(df):,}", border=True)
boxes[1].metric("Dropped out", f"{df['dropout'].mean():.0%}", border=True)
boxes[2].metric("Dropouts caught", f"{results['Recall']:.0%}", border=True,
                help="Recall: of the students who dropped out, how many the model flagged. "
                     "Measured on students it had never seen.")
boxes[3].metric("Correct flags", f"{results['Precision']:.0%}", border=True,
                help="Precision: of the students flagged, how many really dropped out. "
                     "Measured on students the model had never seen.")

left, right = st.columns([3, 2], gap="large")
with left:
    st.subheader("Dropout rate by subjects passed")
    few = df[df["subjects_passed"] <= 8]
    rate = few.groupby("subjects_passed")["dropout"].mean() * 100
    bar_chart(rate[::-1], "Students who dropped out (%)", [f"{v:.0f}%" for v in rate[::-1]])
    st.caption("Each bar is the number of subjects passed in the first semester (0 to 8).")
with right:
    st.subheader("What you can do here")
    st.page_link("views/predict.py", label="Check one student", icon=":material/person:")
    st.page_link("views/class_upload.py", label="Check a whole class", icon=":material/groups:")
    st.page_link("views/explore.py", label="Explore the data", icon=":material/bar_chart:")
    st.page_link("views/cleaning.py", label="See how the data was cleaned",
                 icon=":material/cleaning_services:")
    st.page_link("views/model.py", label="See how the models were trained",
                 icon=":material/model_training:")
    st.info("A score is a reason to talk to a student. It is not a decision about them.")
