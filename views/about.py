import streamlit as st

st.title("Limitations and source")
st.markdown("""
**When the result may be unreliable**
- The data comes from one institution in Portugal, so results may differ in Pakistan.
- Grades were changed to percentages, but 70% in Portugal may not mean the same as 70% here.
- The model has not seen Pakistani students. The degree you pick is a label and does not change the
  score.
- The data is about university students, so the app should not be used for school or college students.
- There is no attendance data, and personal reasons such as illness or family are not recorded.
- "Not dropout" includes students who were still enrolled. Some of them may leave later.

**How to use the score**
- It ranks risk from 0 to 100. A score of 70 does not mean a 70% chance.
- Use it to offer help, never to punish or reject a student.

**Data source**

Realinho, V., Vieira Martins, M., Machado, J. and Baptista, L. (2021).
*Predict Students' Dropout and Academic Success*. UCI Machine Learning Repository. CC BY 4.0.
https://doi.org/10.24432/C5MC89
""")
