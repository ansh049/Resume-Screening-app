import os
import pickle

from utils.text_cleaner import clean_resume

MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models")


def _load_pickle(*candidate_names):
    for name in candidate_names:
        path = os.path.join(MODEL_DIR, name)
        if os.path.exists(path):
            with open(path, "rb") as f:
                return pickle.load(f)
    return None


# Accepts either the names from the Resume-Parser tree or the names saved
# by the training notebook (tfidf.pkl / clf.pkl / encoder.pkl).
_tfidf = _load_pickle("tfidf.pkl")
_classifier = _load_pickle("resume_classifier.pkl", "clf.pkl")
_label_encoder = _load_pickle("label_encoder.pkl", "encoder.pkl")

MODEL_AVAILABLE = all([_tfidf, _classifier, _label_encoder])


def predict_category(text):
    if not MODEL_AVAILABLE:
        return {
            "category": "Unknown",
            "confidence": None,
            "note": (
                "Classifier not loaded — copy tfidf.pkl, resume_classifier.pkl "
                "(or clf.pkl) and label_encoder.pkl (or encoder.pkl) into the "
                "models/ folder to enable category prediction."
            ),
        }

    cleaned = clean_resume(text)
    vector = _tfidf.transform([cleaned])
    pred = _classifier.predict(vector)[0]
    category = _label_encoder.inverse_transform([pred])[0]

    confidence = None
    if hasattr(_classifier, "predict_proba"):
        proba = _classifier.predict_proba(vector)[0]
        confidence = round(float(max(proba)) * 100, 2)

    return {"category": str(category), "confidence": confidence, "note": None}
