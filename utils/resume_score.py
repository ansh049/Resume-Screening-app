import re


def compute_score(parsed, resume_text, matched_skills):
    """Heuristic 0-100 resume score with a breakdown and improvement suggestions.
    This is not the classifier's confidence — it's a separate, rule-based quality check.
    """
    breakdown = {}
    score = 0

    # Contact info completeness - up to 20 pts
    contact_pts = 0
    if parsed.get("email"):
        contact_pts += 8
    if parsed.get("phone"):
        contact_pts += 7
    if parsed.get("linkedin"):
        contact_pts += 5
    breakdown["contact_info"] = contact_pts
    score += contact_pts

    # Education mentioned - up to 15 pts
    edu_pts = 15 if parsed.get("education") else 0
    breakdown["education"] = edu_pts
    score += edu_pts

    # Skill coverage - up to 25 pts (scaled, capped around 15 distinct skills)
    skill_count = len(matched_skills)
    skill_pts = min(25, round((skill_count / 15) * 25))
    breakdown["skills"] = skill_pts
    score += skill_pts

    # Experience - up to 20 pts
    exp_years = parsed.get("experience_years")
    exp_pts = min(20, exp_years * 3) if exp_years else 0
    breakdown["experience"] = exp_pts
    score += exp_pts

    # Length / level of detail - up to 10 pts
    word_count = len(resume_text.split())
    if 200 <= word_count <= 1200:
        length_pts = 10
    elif word_count < 200:
        length_pts = round((word_count / 200) * 10)
    else:
        length_pts = 6
    breakdown["length"] = length_pts
    score += length_pts

    # Quantifiable achievements - up to 10 pts (numbers, %, $ signs)
    numbers_found = len(re.findall(r"\b\d+%|\$\d+|\b\d{2,}\b", resume_text))
    achievement_pts = min(10, numbers_found)
    breakdown["achievements"] = achievement_pts
    score += achievement_pts

    suggestions = []
    if contact_pts < 20:
        suggestions.append("Add missing contact details (email, phone, or LinkedIn).")
    if edu_pts == 0:
        suggestions.append("Add an education section with your degree(s).")
    if skill_pts < 15:
        suggestions.append("List more relevant technical or soft skills.")
    if exp_pts < 10:
        suggestions.append("Clarify your years of professional experience.")
    if length_pts < 8:
        suggestions.append("Resume looks too short or too long — aim for roughly 300-900 words.")
    if achievement_pts < 5:
        suggestions.append("Add quantifiable achievements (numbers, percentages, dollar impact).")

    return {
        "total_score": min(100, score),
        "breakdown": breakdown,
        "suggestions": suggestions,
    }
