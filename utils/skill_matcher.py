import csv
import os
import re


def load_skills(csv_path):
    """Load (skill, category) pairs from datasets/skills.csv."""
    skills = []
    if not os.path.exists(csv_path):
        return skills

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            skill = (row.get("skill") or "").strip()
            category = (row.get("category") or "General").strip()
            if skill:
                skills.append((skill, category))
    return skills


def match_skills(text, skills):
    """Return skills from the dataset that appear in text, as whole-word/phrase matches."""
    text_lower = text.lower()
    matched = []
    for skill, category in skills:
        pattern = r"(?<![a-zA-Z0-9])" + re.escape(skill.lower()) + r"(?![a-zA-Z0-9])"
        if re.search(pattern, text_lower):
            matched.append({"skill": skill, "category": category})
    return matched


def group_by_category(matched_skills):
    grouped = {}
    for item in matched_skills:
        grouped.setdefault(item["category"], []).append(item["skill"])
    return grouped
