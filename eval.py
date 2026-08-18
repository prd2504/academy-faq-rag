"""Runs the golden set through retrieval + generation, scores both.
Retrieval metric: top-1 hit rate (did the correct doc get retrieved for
answerable questions). Generation metric: keyword presence for answerable
questions, correct refusal for unanswerable ones. Deterministic on purpose --
no LLM-as-judge here yet, and the README says exactly why."""
import json
from corpus import DOCS
from bm25 import BM25
from generate import generate

ids = list(DOCS.keys())
texts = [DOCS[i] for i in ids]
bm25 = BM25(ids, texts)

golden = json.load(open("golden.json"))

retrieval_hits = 0
retrieval_total = 0
gen_correct = 0
gen_total = 0
no_key = False
rows = []

for item in golden:
    top = bm25.retrieve(item["question"], top_k=1)
    top_doc = top[0][0] if top else None

    if item["answerable"]:
        retrieval_total += 1
        hit = top_doc == item["expected_doc"]
        retrieval_hits += hit
    else:
        hit = None

    context = DOCS[top_doc] if top_doc else ""
    answer, err = generate(item["question"], context)

    if err == "NO_API_KEY":
        no_key = True
        rows.append((item["id"], item["question"], top_doc, hit, "SKIPPED (no API key)", None))
        continue

    gen_total += 1
    ans_lower = (answer or "").lower()
    if item["answerable"]:
        correct = any(k.lower() in ans_lower for k in item["keywords"])
    else:
        correct = "don't have that information" in ans_lower
    gen_correct += correct
    rows.append((item["id"], item["question"], top_doc, hit, answer, correct))

print(f"{'ID':<4}{'Q':<48}{'retrieved':<14}{'hit':<7}{'answer'}")
for r in rows:
    qid, q, doc, hit, ans, correct = r
    hit_s = "-" if hit is None else ("✓" if hit else "✗")
    correct_s = "" if correct is None else (" [✓]" if correct else " [✗]")
    print(f"{qid:<4}{q[:46]:<48}{(doc or '-'):<14}{hit_s:<7}{(ans or '')[:60]}{correct_s}")

print()
print(f"Retrieval: {retrieval_hits}/{retrieval_total} top-1 hits on answerable questions")
if no_key:
    print("Generation: SKIPPED — no ANTHROPIC_API_KEY in environment. Retrieval-only run.")
else:
    print(f"Generation: {gen_correct}/{gen_total} correct (keyword match / correct refusal)")
