import re

try:
    import spacy

    try:
        _NLP = spacy.load("en_core_web_sm")
        SPACY_AVAILABLE = True
    except OSError:
        _NLP = None
        SPACY_AVAILABLE = False
except ImportError:
    _NLP = None
    SPACY_AVAILABLE = False

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(
    r"(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{2,4}\)?[-.\s]?)?\d{3,4}[-.\s]?\d{3,4}(?:[-.\s]?\d{2,4})?"
)
LINKEDIN_RE = re.compile(r"(?:https?://)?(?:www\.)?linkedin\.com/[a-zA-Z0-9\-_/]+", re.IGNORECASE)
GITHUB_RE = re.compile(r"(?:https?://)?(?:www\.)?github\.com/[a-zA-Z0-9\-_/]+", re.IGNORECASE)
YEAR_RE = re.compile(r"(?:19|20)\d{2}")
EXPERIENCE_YEAR_RE = re.compile(r"(\d{1,2})\+?\s*(?:years|yrs)\s*(?:of)?\s*experience", re.IGNORECASE)

EDUCATION_KEYWORDS = [
    "bachelor", "master", "phd", "ph.d", "doctorate", "b.sc", "m.sc", "bsc", "msc",
    "mba", "b.tech", "m.tech", "btech", "mtech", "associate degree",
    "diploma", "high school", "b.a.", "m.a.", "b.e.", "m.e.", "b.com", "m.com",
]


def extract_email(text):
    match = EMAIL_RE.search(text)
    return match.group(0) if match else None


def extract_phone(text):
    for match in PHONE_RE.finditer(text):
        candidate = match.group(0)
        digits = re.sub(r"\D", "", candidate)
        if 9 <= len(digits) <= 13:
            return candidate.strip()
    return None


def _normalize_link(match):
    if not match:
        return None
    url = match.group(0)
    if not url.lower().startswith("http"):
        url = "https://" + url
    return url


def extract_linkedin(text):
    return _normalize_link(LINKEDIN_RE.search(text))


def extract_github(text):
    return _normalize_link(GITHUB_RE.search(text))


def extract_name(text):
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    if not lines:
        return None
    top_chunk = "\n".join(lines[:5])

    if SPACY_AVAILABLE:
        doc = _NLP(top_chunk)
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                return ent.text.strip()

    # Heuristic fallback: first short, title-cased line with no email/phone/digits
    for line in lines[:5]:
        if EMAIL_RE.search(line) or re.search(r"\d{3,}", line):
            continue
        words = line.split()
        if 1 < len(words) <= 4 and all(w[0].isupper() for w in words if w[:1].isalpha()):
            return line

    return lines[0]


def extract_education(text):
    text_lower = text.lower()
    found = []
    for kw in EDUCATION_KEYWORDS:
        idx = text_lower.find(kw)
        if idx != -1:
            start = max(0, idx - 40)
            end = min(len(text), idx + 80)
            snippet = " ".join(text[start:end].split())
            found.append(snippet)

    seen, unique = set(), []
    for item in found:
        if item not in seen:
            seen.add(item)
            unique.append(item)
    return unique[:5]


def extract_experience_years(text):
    explicit = EXPERIENCE_YEAR_RE.search(text)
    if explicit:
        return int(explicit.group(1))

    years = sorted(set(int(y) for y in YEAR_RE.findall(text)))
    if len(years) >= 2:
        span = years[-1] - years[0]
        if 0 < span <= 50:
            return span
    return None


def extract_all(text):
    return {
        "name": extract_name(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "linkedin": extract_linkedin(text),
        "github": extract_github(text),
        "education": extract_education(text),
        "experience_years": extract_experience_years(text),
    }
