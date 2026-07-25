from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def match_resume_to_jd(resume_text, jd_text, resume_skills=None, jd_skills=None):
    """Compare a resume against a job description.
    Returns an overall similarity score plus matched/missing skills if skill
    lists are provided (from utils.skill_matcher.match_skills).
    """
    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf_matrix = vectorizer.fit_transform([resume_text, jd_text])
    similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]

    result = {
        "similarity_score": round(float(similarity) * 100, 2),
        "matched_skills": [],
        "missing_skills": [],
    }

    if resume_skills is not None and jd_skills is not None:
        resume_set = {s["skill"].lower(): s["skill"] for s in resume_skills}
        jd_set = {s["skill"].lower(): s["skill"] for s in jd_skills}
        matched_keys = set(jd_set) & set(resume_set)
        missing_keys = set(jd_set) - set(resume_set)
        result["matched_skills"] = sorted(jd_set[k] for k in matched_keys)
        result["missing_skills"] = sorted(jd_set[k] for k in missing_keys)

    return result
