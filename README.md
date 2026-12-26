# 🎓 Student Academic Risk Predictor

A web app that uses first-semester results to spot students who may be at risk of dropping out,
so that a teacher or adviser can help early.

## What it does

- **Overview:** the main numbers at a glance.
- **Explore the data:** compare dropout rates by field of study, age, fees and more, with filters.
- **One student:** fill in a form and get a risk score, what affected it and ideas for support.
- **Whole class:** upload a CSV and see who is most at risk.
- **Data cleaning:** every check that was done and what it found.
- **Model training:** how the models were trained, compared and chosen.

## Install and run

Tested with Python 3.13.

```
pip install -r requirements.txt
streamlit run app.py
```

The trained model is already included. To repeat every step:

```
python clean_data.py
python train.py
python test_cases.py
```

## Dataset

*Predict Students' Dropout and Academic Success*, UCI Machine Learning Repository
(Realinho, Vieira Martins, Machado and Baptista, 2021), licence CC BY 4.0:
https://doi.org/10.24432/C5MC89

It has 4,424 students and 36 features. The target is **Dropout** (1) or **not dropout** (0).
After cleaning, 4,244 students are left. "Not dropout" combines the original Graduate and Enrolled groups. The model uses 10 of the features.
Second-semester results are left out so that the warning comes early.

## Data cleaning

There were no empty cells, duplicate rows, unknown labels or impossible values. One hidden problem
was found: 180 students had 0 subjects, 0 exams and a grade of 0, yet 75 of them graduated.
The zeros mean "not recorded", so those rows were removed. All 180 were in one course.

Portuguese grades (out of 20 and out of 200) were changed to marks out of 100.

Course was left out of the model. It carried Portuguese patterns that would give two identical
Pakistani students very different scores, and removing it cost only about 0.006 in F1-score. The
app lists degrees taught in Pakistan as a label, and the score does not use them. In the charts,
the 17 Portuguese courses are grouped into 7 fields of study.

## Models tested

The clean data was split into 80% training and 20% test. Models were compared by 5-fold
cross-validation F1-score on the training data. If models are closer than the normal spread
between folds, the simplest one is used.

| Model | CV F1 (spread) | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|---|---|
| **Logistic Regression (chosen)** | 0.753 (0.019) | 0.853 | 0.761 | 0.781 | 0.771 | 0.906 |
| Random Forest | 0.754 (0.020) | 0.836 | 0.724 | 0.781 | 0.751 | 0.907 |
| Gradient Boosting | 0.753 (0.017) | 0.839 | 0.726 | 0.788 | 0.756 | 0.901 |

Always guessing "not dropout" would give 0.683 accuracy and find no dropouts.
The cross-validation scores are a tie, so Logistic Regression was chosen as the simplest model.

## Testing

Nine cases were run through the real app. See [TEST_RESULTS.md](TEST_RESULTS.md).
All nine behaved as expected. The average student scored 29, very close to the Medium line of 30.

## Limitations

- The data is from one institution in Portugal, so results may differ in other countries.
- The model has not seen Pakistani students, and it does not use the student's degree.
- It is for university students, not for school or college students.
- There is no attendance data, and personal reasons for leaving are not recorded.
- The score ranks risk. It is not an exact probability.
- The app should support a conversation with a student, not make a decision about them.

## Files

| File | Purpose |
|---|---|
| `clean_data.py` | Checks and cleans the raw data |
| `train.py` | Trains and compares the models, saves the best one |
| `app.py` | Starts the app and makes the menu |
| `views/` | One file for each page of the app |
| `helpers.py` | Functions shared by the pages |
| `test_cases.py` | Runs the test cases |
| `data/` | The raw dataset and the clean one |
| `results/` | The saved model, scores, cleaning log and a sample CSV |
