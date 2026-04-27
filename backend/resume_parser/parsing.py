import re
import spacy
from pdfminer.high_level import extract_text
import docx
import io

nlp = spacy.load("en_core_web_sm")

def extract_text_from_pdf(file_stream):
    return extract_text(file_stream)

def extract_text_from_docx(file_stream):
    doc = docx.Document(file_stream)
    return "\n".join([para.text for para in doc.paragraphs])

def clean_text(text):
    text = re.sub(r'\s+', ' ', text)  # Remove extra spaces
    # Keep alphanumeric + specific chars often used in tech skills (., +, #, -)
    # We replace other punctuation with space to avoid merging words
    text = re.sub(r'[^a-zA-Z0-9\s\.\+\#\-]', ' ', text) 
    return text.lower().strip()

from spacy.matcher import PhraseMatcher

from .skills_master_list import SKILL_DB, SKILL_ALIASES

# Initialize Matcher globally to avoid reloading overhead
matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
# Add patterns for both canonical skills AND their aliases (to ensure detection)
patterns = [nlp.make_doc(text) for text in SKILL_DB]
for alias in SKILL_ALIASES.keys():
    patterns.append(nlp.make_doc(alias))
    
matcher.add("SKILLS", patterns)

def extract_skills(text):
    # Advanced extraction using SpaCy PhraseMatcher
    doc = nlp(text)
    found_skills = set()
    
    # 1. Exact Phrase Matching (High Accuracy for known skills)
    matches = matcher(doc)
    for match_id, start, end in matches:
        span = doc[start:end]
        raw_skill = span.text.lower()
        
        # Normalize skill if it has an alias
        canonical_skill = SKILL_ALIASES.get(raw_skill, raw_skill)
        found_skills.add(canonical_skill)
        
    return list(found_skills)
