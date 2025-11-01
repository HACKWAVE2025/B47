import re
from bs4 import BeautifulSoup

def clean_text(text):
    if not isinstance(text, str):
        return ""
    # Remove HTML tags
    text = BeautifulSoup(text, "html.parser").get_text()
    # Remove URLs
    text = re.sub(r'http\S+|www\S+', '', text)
    # Remove numbers & special chars
    text = re.sub(r'[^A-Za-z\s]', '', text)
    # Lowercase and trim spaces
    text = text.lower().strip()
    return text
