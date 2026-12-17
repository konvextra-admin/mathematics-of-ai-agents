"""Read-only document tool — Konvextra §5 exemplar (outcome separate from worker state)."""


def read_text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def read_document(path):
    # Tool T: returns outcome only; worker owns transition to SUMMARIZE or FAILURE.
    try:
        text = read_text(path)
        return {"ok": True, "text": text}
    except OSError:
        return {"ok": False, "text": None}