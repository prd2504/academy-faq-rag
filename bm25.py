"""Hand-rolled Okapi BM25. No dependencies on purpose — this is the mechanism
NetworkChuck/Hussein-Nasser-style "how does it actually work" curiosity wants,
not a library call. k1=1.5, b=0.75 are the standard defaults."""
import math
import re
from collections import Counter


# Function words that carry no retrieval signal. Without this, "the" decided
# golden Q9: doc_dadar says "The" twice, doc_bhandup never does, so "What time
# does the Bhandup batch end?" went to Dadar. Kept short and generic on purpose.
STOPWORDS = frozenset(
    "a an the is are was were be at on in of to for and or does do did what "
    "when which who how many there it its this that with by from have has".split()
)


def tokenize(text):
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOPWORDS]


class BM25:
    def __init__(self, doc_ids, doc_texts, k1=1.5, b=0.75):
        self.k1, self.b = k1, b
        self.doc_ids = doc_ids
        self.tokenized = [tokenize(t) for t in doc_texts]
        self.doc_len = [len(d) for d in self.tokenized]
        self.avgdl = sum(self.doc_len) / len(self.doc_len)
        self.freqs = [Counter(d) for d in self.tokenized]
        self.N = len(doc_ids)

        df = Counter()
        for d in self.tokenized:
            for term in set(d):
                df[term] += 1
        self.idf = {
            term: math.log((self.N - n + 0.5) / (n + 0.5) + 1)
            for term, n in df.items()
        }

    def score(self, query):
        q_terms = tokenize(query)
        scores = []
        for i in range(self.N):
            s = 0.0
            dl = self.doc_len[i]
            for term in q_terms:
                if term not in self.idf:
                    continue
                f = self.freqs[i].get(term, 0)
                numer = f * (self.k1 + 1)
                denom = f + self.k1 * (1 - self.b + self.b * dl / self.avgdl)
                s += self.idf[term] * (numer / denom) if denom else 0
            scores.append(s)
        ranked = sorted(zip(self.doc_ids, scores), key=lambda x: -x[1])
        return ranked

    def retrieve(self, query, top_k=1, allowed=None):
        """allowed: optional set of doc ids to restrict to (metadata filter)."""
        ranked = self.score(query)
        if allowed:
            ranked = [r for r in ranked if r[0] in allowed]
        return ranked[:top_k]
