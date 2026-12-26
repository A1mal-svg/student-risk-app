# Step 3: the app. Run with:  streamlit run app.py
# This file only makes the menu. Each page is a file in the views folder.

import streamlit as st

st.set_page_config(page_title="Student Risk Predictor", page_icon="🎓", layout="wide")

pages = {
    "Dashboard": [
        st.Page("views/overview.py", title="Overview", icon=":material/home:", default=True),
        st.Page("views/explore.py", title="Explore the data", icon=":material/bar_chart:"),
    ],
    "Predict": [
        st.Page("views/predict.py", title="One student", icon=":material/person:"),
        st.Page("views/class_upload.py", title="Whole class", icon=":material/groups:"),
    ],
    "How it was built": [
        st.Page("views/cleaning.py", title="Data cleaning", icon=":material/cleaning_services:"),
        st.Page("views/model.py", title="Model training", icon=":material/model_training:"),
        st.Page("views/about.py", title="Limitations and source", icon=":material/info:"),
    ],
}
st.navigation(pages).run()
