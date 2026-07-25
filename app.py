import os
import json
import uuid
from datetime import datetime

from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, send_from_directory
)
from werkzeug.utils import secure_filename

from utils.pdf_reader import extract_text
from utils.entity_extractor import extract_all
from utils.skill_matcher import load_skills, match_skills, group_by_category
from utils.predictor import predict_category, MODEL_AVAILABLE
from utils.resume_score import compute_score
from utils.jd_matcher import match_resume_to_jd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
DATA_FILE = os.path.join(BASE_DIR, "data", "history.json")
SKILLS_CSV = os.path.join(BASE_DIR, "datasets", "skills.csv")
ALLOWED_EXTENSIONS = {"pdf", "docx", "doc", "txt"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")

SKILLS = load_skills(SKILLS_CSV)


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def load_history():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def save_history_record(record):
    history = load_history()
    history.insert(0, record)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)


@app.route("/")
def index():
    return render_template("index.html", model_available=MODEL_AVAILABLE)


@app.route("/upload", methods=["POST"])
def upload():
    if "resume" not in request.files:
        flash("No file selected.")
        return redirect(url_for("index"))

    file = request.files["resume"]
    if file.filename == "":
        flash("No file selected.")
        return redirect(url_for("index"))

    if not allowed_file(file.filename):
        flash("Unsupported file type. Please upload a PDF, DOCX or TXT file.")
        return redirect(url_for("index"))

    original_name = secure_filename(file.filename)
    unique_name = f"{uuid.uuid4().hex}_{original_name}"
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)
    file.save(filepath)

    try:
        raw_text = extract_text(filepath)
    except Exception as exc:  # noqa: BLE001 - surface any parsing failure to the user
        flash(f"Could not read this file: {exc}")
        return redirect(url_for("index"))

    if not raw_text or not raw_text.strip():
        flash("No readable text was found in this file.")
        return redirect(url_for("index"))

    parsed = extract_all(raw_text)
    matched_skills = match_skills(raw_text, SKILLS)
    skills_grouped = group_by_category(matched_skills)
    category_result = predict_category(raw_text)
    score_result = compute_score(parsed, raw_text, matched_skills)

    jd_text = request.form.get("job_description", "").strip()
    jd_result = None
    if jd_text:
        jd_skills = match_skills(jd_text, SKILLS)
        jd_result = match_resume_to_jd(raw_text, jd_text, matched_skills, jd_skills)

    record = {
        "id": uuid.uuid4().hex,
        "filename": original_name,
        "stored_filename": unique_name,
        "uploaded_at": datetime.utcnow().isoformat(),
        "name": parsed.get("name"),
        "email": parsed.get("email"),
        "phone": parsed.get("phone"),
        "category": category_result["category"],
        "confidence": category_result["confidence"],
        "score": score_result["total_score"],
        "skill_count": len(matched_skills),
    }
    save_history_record(record)

    return render_template(
        "result.html",
        filename=original_name,
        parsed=parsed,
        skills=matched_skills,
        skills_grouped=skills_grouped,
        category=category_result,
        score=score_result,
        jd_result=jd_result,
        model_available=MODEL_AVAILABLE,
    )


@app.route("/dashboard")
def dashboard():
    history = load_history()
    total = len(history)
    avg_score = round(sum(h["score"] for h in history) / total, 1) if total else 0

    category_counts = {}
    for h in history:
        category_counts[h["category"]] = category_counts.get(h["category"], 0) + 1

    return render_template(
        "dashboard.html",
        history=history,
        total=total,
        avg_score=avg_score,
        category_counts=category_counts,
    )


@app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


@app.errorhandler(413)
def too_large(_e):
    flash("File too large. Maximum upload size is 5 MB.")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
