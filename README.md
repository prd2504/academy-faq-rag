# academy-faq-rag

A small, real RAG + eval pipeline over my badminton academy's batch schedule.
Built to close one specific gap: I'd never shipped retrieval or an eval before,
despite RAG being a baseline requirement in nearly every AI-engineer JD I was
applying against.

Every fact in the corpus traces to the real operational data behind
[JarvisOS](https://github.com/prd2504) — the academy's actual batch schedule.
Nothing here is a toy dataset.

## What's in it

- `corpus.py` — 5 documents, one per centre, real batch timings
- `bm25.py` — hand-rolled Okapi BM25 (no dependencies, on purpose — the point
  was understanding the mechanism, not calling a library), with a short
  stopword list
- `retrieve.py` — metadata filter in front of BM25: if a question names
  exactly one centre, only that centre's document can answer it
- `generate.py` — Claude call that answers **only** from retrieved context,
  and says "I don't have that information" rather than guess. Same fail-closed
  instinct as the financial parser in JarvisOS: a wrong answer is worse than
  an honest gap.
- `golden.json` — 14 real questions: 11 answerable, 3 deliberately not (fees,
  head coach, Sunday batches — none of which are in the corpus), to test
  whether the system stays honest when it doesn't know something.
- `eval.py` — scores retrieval (top-1 hit rate) and generation (keyword match
  / correct refusal) separately, since "retrieved the right document" and
  "gave the right answer" are different failure modes.
- `test_retrieval.py` — retrieval regression test, run by GitHub Actions on
  every push (no API key needed)

## Results (retrieval)

### v1, 19 Aug 2026: plain BM25

```
Retrieval: 9/11 top-1 hits on answerable questions
```

Two real misses, both explainable, not swept under the rug:

- **"Is there a badminton batch on Tuesday at RBI Colony?"** retrieved
  `doc_general` instead of `doc_rbi` — the word "badminton" only appears in
  the general document, and BM25 weighted that shared term over "Tuesday" and
  "RBI Colony," which both live in the correct doc. Pure lexical overlap can't
  tell "the word that's in this question" from "the word that answers it."
- **"What time does the Bhandup batch end?"** retrieved `doc_dadar` instead of
  `doc_bhandup` — with only 5 documents in the corpus, BM25's IDF term is
  unstable; common words carry more weight than they should at this scale.

Both are the textbook argument for hybrid search (dense + lexical) over
lexical alone, and I'd rather have found that out by hitting it than by
reading about it.

### v2, Dec 2026: stopwords + metadata filter

```
Retrieval: 11/11 top-1 hits on answerable questions
```

Each miss got the smallest fix that addresses its actual cause:

| Miss | Root cause on inspection | Fix | Result |
|---|---|---|---|
| Bhandup "batch end" → `doc_dadar` | `the`: Dadar's doc says "The" twice, Bhandup's never does. A function word decided the ranking. | Stopword list in `tokenize()` | Fixed (10/11) |
| RBI Colony "badminton … Tuesday" → `doc_general` | The rare word "badminton" outvoted the centre name. BM25 can't tell which words name the *subject*. | Metadata filter: a question naming one centre only searches that centre's doc | Fixed (11/11) |

Caveat, stated plainly: 11 questions is a tiny set and these fixes were made
while looking at it, so 11/11 is a regression floor, not an accuracy claim.
Dense/hybrid retrieval is still the next step for questions that don't name
a centre.

## Generation eval

Not yet run — needs `ANTHROPIC_API_KEY` in the environment (get one at
console.anthropic.com; never commit it, `.env` is gitignored). Once set:

```
export ANTHROPIC_API_KEY=sk-ant-...
python3 eval.py
```

Model defaults to `claude-haiku-5-5` (cheap, and the task is lookup, not
reasoning); override with `ANTHROPIC_MODEL`.

## Honest scope

This is a first real pass, not a finished system. What I'd do next: switch
to hybrid (dense + BM25) retrieval to fix the two failures above, replace the
keyword-match generation scorer with a proper LLM-as-judge (and be honest
about where that's itself untrustworthy — it's not a free upgrade), and grow
the golden set past 14 questions before trusting the percentage too much.
