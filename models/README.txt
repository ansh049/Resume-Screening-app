Place your trained artifacts here (from the resume classification notebook):

- tfidf.pkl
- resume_classifier.pkl   (or clf.pkl)
- label_encoder.pkl       (or encoder.pkl)

utils/predictor.py looks for either naming convention, so you can drop in the
files exactly as they were saved by the notebook without renaming them.

If these files are missing, the app still runs — name/email/phone/skills
extraction and resume scoring all work without a classifier. Only the
"Predicted Category" section will show "Unknown" until you add the files.
