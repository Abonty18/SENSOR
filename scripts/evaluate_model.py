"""Score SENSOR's model on a labelled CSV exactly as the tool runs it.

    python scripts/evaluate_model.py test_1594.csv

The CSV needs a text column (`Review` or `content`) and a `Label` column
(0 = feature request, 1 = bug report, 2 = privacy-irrelevant), as in the
Zenodo dataset.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pandas as pd  # noqa: E402
from sklearn.metrics import accuracy_score, classification_report, f1_score  # noqa: E402

import model_loader  # noqa: E402

df = pd.read_csv(sys.argv[1])
col = "Review" if "Review" in df.columns else "content"
pred = model_loader.predict_labels(df[col].astype(str).tolist())
print(f"Model: {model_loader.MODEL_NAME}")
print(f"Accuracy: {accuracy_score(df['Label'], pred):.4f}  Macro-F1: {f1_score(df['Label'], pred, average='macro'):.4f}")
print(classification_report(df["Label"], pred, target_names=["PFR", "PB", "PIR"], digits=4))
