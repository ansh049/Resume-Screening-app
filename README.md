# Resume-Screening-app (Resume Parser - Flask)

Upload a resume (PDF/DOCX/TXT) and extract name, email, phone, LinkedIn/GitHub,
education, years of experience, and matched skills. Optionally paste a job
description to get a match score and skill gap analysis. Predicted category
comes from the classifier built in the companion notebook.

## Setup

```bash
cd Resume-Parser
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
python -m spacy download en_core_web_sm   # optional but improves name extraction
```

## Add the trained model (optional but recommended)

Copy these three files from the classification notebook into `models/`:

- `tfidf.pkl`
- `resume_classifier.pkl` (or `clf.pkl`)
- `label_encoder.pkl` (or `encoder.pkl`)

Without them, the app still runs — extraction, skills, and scoring all work.
Only "Predicted Category" shows "Unknown" until the files are added.

## Run

```bash
python app.py
```

Then open http://127.0.0.1:5000

## What each part does

- `app.py` — routes: `/` upload form, `/upload` handles parsing, `/dashboard`
  shows history of processed resumes (stored in `data/history.json`).
- `utils/pdf_reader.py` — extracts raw text from PDF, DOCX, TXT.
- `utils/text_cleaner.py` — text cleaning, kept in sync with the notebook's
  preprocessing so the classifier sees the same kind of input it was trained on.
- `utils/entity_extractor.py` — regex + optional spaCy NER for name, email,
  phone, LinkedIn, GitHub, education, experience years.
- `utils/skill_matcher.py` — matches resume text against `datasets/skills.csv`.
- `utils/predictor.py` — loads the pickled vectorizer/classifier/encoder and
  predicts a category with confidence.
- `utils/resume_score.py` — rule-based 0-100 quality score with suggestions
  (contact completeness, education, skill count, experience, length,
  quantifiable achievements).
- `utils/jd_matcher.py` — TF-IDF cosine similarity between resume and a pasted
  job description, plus matched/missing skills.

## Notes

- Max upload size is 5 MB (`app.config["MAX_CONTENT_LENGTH"]`).
- `datasets/skills.csv` is a starting list — extend it with skills relevant to
  your domain for better matching.
- History is stored in a flat JSON file for simplicity; swap in SQLite/Postgres
  if you need concurrent writes or larger scale.
