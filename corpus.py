"""Knowledge base for the academy FAQ bot.
Every fact here traces directly to 04_BUILDER_ACADEMY/BATCHES.json and README.md
in the Life OS repo — nothing invented. Chunked one document per centre, which
is the natural retrieval unit for this domain (a question about Dadar timings
should never need to touch Bhandup's document).
"""

DOCS = {
    "doc_general": (
        "BBA Sports Academy is a badminton coaching academy with four centres "
        "in Mumbai: Dadar, RBI Colony, Ruia College, and Bhandup."
    ),
    "doc_dadar": (
        "Dadar centre runs two batches. The weekday batch is Monday to Friday, "
        "4:00 PM to 7:00 PM. The weekend batch is Saturday, 11:00 AM to 3:00 PM."
    ),
    "doc_rbi": (
        "RBI Colony centre runs one batch: weekdays, Monday to Friday, "
        "5:00 PM to 7:00 PM."
    ),
    "doc_ruia": (
        "Ruia College centre runs early morning batches. On Monday, Wednesday, "
        "and Friday there are three batches: 6:00-7:00 AM, 7:00-8:00 AM, and "
        "8:00-9:00 AM. On Tuesday and Thursday there is a 6:00-7:00 AM batch. "
        "On Saturday there is a Games Day session from 7:00 AM to 9:00 AM."
    ),
    "doc_bhandup": (
        "Bhandup centre runs a weekday batch on Tuesday, Thursday, and Friday, "
        "4:00 PM to 7:00 PM."
    ),
}
