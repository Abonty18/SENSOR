"""Review text preprocessing, identical to the pipeline that built the dataset.

Copied from the dataset notebook "0.1. Data_Preprocessing.ipynb":
`preprocessor` produced the `Review` column of the Zenodo files and
`postprocessor` produced the `Processed` column the models were trained on.
The model must see text prepared the same way, so `prepare` runs both.
"""
import re
from functools import lru_cache

import contractions
import nltk
from nltk.corpus import stopwords, wordnet
from nltk.stem import WordNetLemmatizer
from nltk.tag import pos_tag
from nltk.tokenize import word_tokenize

# Words kept even though NLTK lists many of them as stop words (negations,
# modals and opinion words carry meaning for this task).
CUSTOM_NONSTOP_WORDS = [
    "nay", "null", "nihil", "nonexistent", "naught", "nix", "nope", "nevermore",
    "should", "could", "would", "wouldn", "can", "will", "shall", "not", "no", "never", "shouldn",
    "should've", "could've", "would've", "might've", "must've", "can't", "won't", "shan't",
    "without", "none", "nobody", "nothing", "nowhere", "cannot", "can't", "needn't", "needn",
    "won't", "wouldn't", "shouldn't", "couldn't", "isn't", "aren't", "wasn't",
    "weren't", "doesn't", "don't", "didn't", "hasn't", "haven't", "hadn't", "mustn't",
    "don't like", "do not", "hate", "love", "like", "dislike", "good", "bad", "poor",
    "excellent", "terrible", "great", "awful", "amazing", "disappointed", "satisfied",
    "happy", "unhappy", "awesome", "worst", "best", "perfect", "sad", "horrible",
    "fantastic", "wonderful", "regret", "recommend", "avoid", "trust", "wish", "glad",
    "upset", "pleased", "angry", "disgusted", "furious", "excited", "annoyed",
    "positive", "negative", "unacceptable", "prefer", "ideal", "miss", "enjoy",
    "favorite", "prefer", "bored", "concerned", "let down", "feel", "against",
    "may", "mayn't", "might", "mightn't",
]


_NLTK_RESOURCES = {
    "stopwords": "corpora/stopwords",
    "punkt_tab": "tokenizers/punkt_tab",
    "wordnet": "corpora/wordnet",
    "omw-1.4": "corpora/omw-1.4",
    "averaged_perceptron_tagger_eng": "taggers/averaged_perceptron_tagger_eng",
}


def _has(resource):
    # wordnet and omw are often installed as zip files only
    for name in (resource, resource + ".zip"):
        try:
            nltk.data.find(name)
            return True
        except LookupError:
            pass
    return False


def missing_nltk_data():
    return [pkg for pkg, res in _NLTK_RESOURCES.items() if not _has(res)]


def ensure_nltk_data():
    """Download the NLTK resources that are missing (no-op when all are present)."""
    for pkg in missing_nltk_data():
        nltk.download(pkg, quiet=True)


@lru_cache(maxsize=1)
def _stop_words():
    return set(stopwords.words("english")) - set(CUSTOM_NONSTOP_WORDS)


@lru_cache(maxsize=1)
def _lemmatizer():
    return WordNetLemmatizer()


def _wordnet_pos(tag):
    if tag.startswith("J"):
        return wordnet.ADJ
    if tag.startswith("V"):
        return wordnet.VERB
    if tag.startswith("N"):
        return wordnet.NOUN
    if tag.startswith("R"):
        return wordnet.ADV
    return None


def preprocessor(review):
    review = contractions.fix(review)
    review = review.lower()
    review = re.sub(r"@[^\s]+", " ", review)                 # usernames
    review = re.sub(r"http[^\s]+", " ", review)              # links
    review = re.sub(r"\d+", "", review)                      # numbers
    review = re.sub(r"[^a-zA-Z,;.?!:\s]", " ", review)       # special characters, keep ,;.?!:
    review = re.sub(r"\b\w{1,2}\b", "", review)              # words of 1-2 letters
    return re.sub(r"\s+", " ", review).strip()


def postprocessor(review):
    review = re.sub(r"[^\w\s]", " ", review)
    stop = _stop_words()
    review = " ".join(w for w in word_tokenize(review) if w.lower() not in stop)
    lem = _lemmatizer()
    out = []
    for word, tag in pos_tag(word_tokenize(review)):
        pos = _wordnet_pos(tag)
        out.append(word if pos is None else lem.lemmatize(word, pos))
    return " ".join(out)


def prepare(text):
    """Raw review text -> the form the classifier was trained on."""
    if not isinstance(text, str):
        return ""
    return postprocessor(preprocessor(text))
