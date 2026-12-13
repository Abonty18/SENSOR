"""Load the review classifier and run it on raw review text.

The classifier is a scikit-learn pipeline saved with dill. Its file and the
name shown to users can be changed with the MODEL_PATH and MODEL_NAME
environment variables, so the model can be swapped without code changes.

Raw text is passed through text_preprocessing.prepare first, which is the
exact preprocessing used to build the training data.
"""
import os

import dill

from text_preprocessing import ensure_nltk_data, prepare

DEFAULT_MODEL = os.path.join(os.path.dirname(__file__), "models", "SVM_noSVD_8651_121374.dill")
MODEL_PATH = os.environ.get("MODEL_PATH", DEFAULT_MODEL)
MODEL_NAME = os.environ.get("MODEL_NAME", "Linear SVM (TF-IDF, SGD hinge loss)")
# Shown to developers next to model results. Override with MODEL_NOTE when
# MODEL_PATH points to another model.
DEFAULT_MODEL_NOTE = (
    "Model labels are suggestions to check, not ground truth. On the dataset's "
    "test set the default model reaches 0.85 macro-F1 overall, but on real "
    "Google Play reviews it finds privacy feature requests poorly (F1 about 0.5), "
    "so review those labels by hand."
)
MODEL_NOTE = os.environ.get("MODEL_NOTE", DEFAULT_MODEL_NOTE)

LABELS = {
    0: "Privacy-related feature request",
    1: "Privacy-related bug report",
    2: "Privacy-irrelevant",
}

model = None
try:
    with open(MODEL_PATH, "rb") as f:
        model = dill.load(f)
    ensure_nltk_data()
    print(f"[INFO] Model loaded: {MODEL_NAME} ({os.path.basename(MODEL_PATH)})")
except Exception as e:  # the app still runs; model annotation reports the problem
    print(f"[ERROR] Failed to load model pipeline: {e}")


def predict_labels(texts):
    """Raw review texts -> integer labels (0 PFR, 1 PB, 2 PIR)."""
    if model is None:
        raise RuntimeError("Model is not loaded")
    return [int(p) for p in model.predict([prepare(t) for t in texts])]
