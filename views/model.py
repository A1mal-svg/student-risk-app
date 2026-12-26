import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from helpers import BLUE, LABELS, bar_chart, load_info

info = load_info()
results = pd.read_csv("results/results.csv")
best = info["best_model"]

st.title("Model training")
st.markdown(f"""
1. **Split:** {info['train_rows']:,} students for training and {info['test_rows']:,} kept aside for the final test.
2. **Prepare:** numbers were scaled to a similar range.
3. **Balance:** mistakes on dropouts count more, because there are fewer of them.
4. **Compare:** three models were trained and checked with 5-fold cross-validation.
5. **Choose:** the best cross-validation F1-score wins. If models are tied, the simplest one wins.
6. **Test:** each model was scored on the students kept aside.
""")

st.subheader("Model comparison")
st.dataframe(results, hide_index=True)
st.write(f"The cross-validation F1-scores are closer than the normal spread between folds, so this "
         f"is a tie. The app uses **{best}**, the simplest of the three.")
with st.expander("What do these scores mean?"):
    st.markdown("""
- **CV F1:** average F1-score from 5-fold cross-validation on the training data.
- **CV spread:** how much that score changed between the 5 folds.
- **Accuracy:** share of all predictions that were right.
- **Precision:** of the students flagged, how many really dropped out.
- **Recall:** of the students who dropped out, how many were flagged.
- **F1:** one score that balances precision and recall.
- **ROC-AUC:** how well the model ranks dropouts above other students (0.5 is guessing, 1 is perfect).
""")

left, right = st.columns(2, gap="large")
with left:
    st.subheader("Right and wrong predictions")
    name = st.selectbox("Model", list(info["confusion_matrices"]),
                        index=list(info["confusion_matrices"]).index(best))
    matrix = info["confusion_matrices"][name]
    fig = go.Figure(go.Heatmap(
        z=matrix, x=["Predicted: stay", "Predicted: dropout"],
        y=["Really stayed", "Really dropped out"], text=matrix,
        texttemplate="%{text}", textfont_size=20, colorscale=[[0, "#e3eefb"], [1, BLUE]],
        showscale=False, hovertemplate="%{y}, %{x}: %{z}<extra></extra>"))
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(height=300, margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig)
    missed, caught = matrix[1]
    st.caption(f"{name} caught {caught} of {missed + caught} dropouts and missed {missed}. "
               f"It wrongly flagged {matrix[0][1]} students who stayed.")
with right:
    st.subheader("Which inputs matter most")
    importance = pd.Series(info["importance"]).rename(LABELS).sort_values()
    bar_chart(importance, "Drop in F1-score when this input is shuffled",
              [f"{v:.3f}" for v in importance], height=390)
    st.caption(f"For {best}. A value near zero means the model barely needs that input.")
