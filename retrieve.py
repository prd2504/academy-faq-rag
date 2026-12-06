"""Retrieval = metadata filter + BM25.

Every centre document has one subject: its centre. When a question names a
centre, only that centre's document is a valid answer source, so filter to it
before ranking. This is what fixed golden Q4 ("Is there a badminton batch on
Tuesday at RBI Colony?"): "badminton" only appears in doc_general, and BM25
let that one rare word outvote "RBI Colony". Lexical scoring can't know which
words name the subject; a metadata filter can.

Questions that name no centre (or more than one) fall through to plain BM25.
"""
import re

from bm25 import BM25
from corpus import DOCS

# Centre aliases -> document id. Lowercase, matched on word boundaries.
CENTRE_DOCS = {
    "dadar": "doc_dadar",
    "rbi colony": "doc_rbi",
    "rbi": "doc_rbi",
    "ruia": "doc_ruia",
    "bhandup": "doc_bhandup",
}

_ids = list(DOCS.keys())
_bm25 = BM25(_ids, [DOCS[i] for i in _ids])


def centres_in(question):
    q = question.lower()
    return {doc for alias, doc in CENTRE_DOCS.items() if re.search(rf"\b{re.escape(alias)}\b", q)}


def retrieve(question, top_k=1):
    """Returns [(doc_id, score)]. Empty if nothing in the corpus overlaps the question."""
    named = centres_in(question)
    allowed = named if len(named) == 1 else None
    ranked = _bm25.retrieve(question, top_k=top_k, allowed=allowed)
    if allowed and not ranked:
        ranked = _bm25.retrieve(question, top_k=top_k)
    return [r for r in ranked if r[1] > 0 or allowed]
