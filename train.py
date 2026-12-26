# Step 2: train and compare three models, then save the best one.
# Run with:  python train.py   (run clean_data.py first)

import json
import joblib
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from helpers import COLUMNS

# ---------- 1. Load the clean data ----------
df = pd.read_csv("data/clean_data.csv")
X = df[COLUMNS]
y = df["dropout"]  # 1 = dropout, 0 = not dropout

# ---------- 2. Split: 80% for training, 20% for the final test ----------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

# ---------- 3. Compare three models ----------
# class_weight="balanced" makes the models pay more attention to dropouts,
# because there are fewer of them.
models = {
    "Logistic Regression": LogisticRegression(max_iter=1000, class_weight="balanced"),
    "Random Forest": RandomForestClassifier(n_estimators=300, min_samples_leaf=5,
                                            class_weight="balanced", random_state=42),
    "Gradient Boosting": HistGradientBoostingClassifier(learning_rate=0.05,
                                                        class_weight="balanced",
                                                        random_state=42),
}

results = []
trained = {}
matrices = {}
for name, model in models.items():
    # The scaler puts all numbers on a similar range before the model sees them
    pipe = Pipeline([("scale", StandardScaler()), ("model", model)])
    cv_scores = cross_val_score(pipe, X_train, y_train, cv=5, scoring="f1")
    pipe.fit(X_train, y_train)
    pred = pipe.predict(X_test)
    prob = pipe.predict_proba(X_test)[:, 1]
    results.append({
        "Model": name,
        "CV F1": cv_scores.mean(),
        "CV spread": cv_scores.std(),
        "Accuracy": accuracy_score(y_test, pred),
        "Precision": precision_score(y_test, pred),
        "Recall": recall_score(y_test, pred),
        "F1": f1_score(y_test, pred),
        "ROC-AUC": roc_auc_score(y_test, prob),
    })
    trained[name] = pipe
    matrices[name] = confusion_matrix(y_test, pred).tolist()

results = pd.DataFrame(results).round(3)
print(results.to_string(index=False))

# ---------- 4. Pick the best model ----------
# We choose using cross-validation on the training data, not the test score.
# If models are closer than the normal spread between folds, it is a tie,
# and we take the simplest one. The models above are listed simplest first.
top = results.loc[results["CV F1"].idxmax()]
tied = results[results["CV F1"] >= top["CV F1"] - top["CV spread"]]
best = tied.iloc[0]["Model"]
print("Best model:", best)

# ---------- 5. Which inputs matter most? ----------
# Shuffle one column at a time and see how much the F1-score drops.
importance = permutation_importance(trained[best], X_test, y_test, scoring="f1",
                                    n_repeats=20, random_state=42)

# ---------- 6. Save everything the app needs ----------
joblib.dump(trained[best], "results/model.joblib")
results.to_csv("results/results.csv", index=False)
X_test.head(20).to_csv("results/sample_students.csv", index=False)
info = {
    "best_model": best,
    "train_rows": len(X_train),
    "test_rows": len(X_test),
    "confusion_matrices": matrices,
    "importance": dict(zip(COLUMNS, importance.importances_mean.round(4).tolist())),
    # Typical values of students who did not drop out, used to explain a score
    "typical": X_train[y_train == 0].median().to_dict(),
}
with open("results/info.json", "w") as f:
    json.dump(info, f, indent=2)
