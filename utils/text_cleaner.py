import re


def clean_resume(txt):
    """Same cleaning logic used to preprocess training data for the classifier.
    Keep this in sync with the notebook's cleanResume() so predictions stay accurate.
    """
    txt = txt.lower()
    clean_text = re.sub(r"http\S+\s", " ", txt)
    clean_text = re.sub(r"RT|cc", " ", clean_text)
    clean_text = re.sub(r"#\S+\s", " ", clean_text)
    clean_text = re.sub(r"@\S+", "  ", clean_text)
    clean_text = re.sub("[%s]" % re.escape("""!"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~"""), " ", clean_text)
    clean_text = re.sub(r"[^\x00-\x7f]", " ", clean_text)
    clean_text = re.sub(r"\s+", " ", clean_text)
    return clean_text.strip()


def normalize_whitespace(text):
    """Lighter cleanup used for display/entity extraction (keeps case & punctuation)."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()
