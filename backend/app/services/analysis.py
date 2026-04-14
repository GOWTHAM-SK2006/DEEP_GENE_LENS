DNA_ALPHABET = set("ACGTN")


def normalize_sequence(raw: str) -> str:
    s = raw.strip()
    if not s:
        return ""

    lines = s.splitlines()
    if lines and lines[0].startswith(">"):
        lines = [ln for ln in lines if not ln.startswith(">")]

    joined = "".join(lines)
    cleaned = "".join(ch for ch in joined.upper() if ch.isalpha())
    return cleaned


def validate_sequence(seq: str) -> None:
    if not seq:
        raise ValueError("Sequence is empty")
    bad = sorted({c for c in seq.upper() if c not in DNA_ALPHABET})
    if bad:
        raise ValueError(f"Invalid characters in sequence: {''.join(bad)}")


def base_counts(seq: str) -> dict[str, int]:
    seq = seq.upper()
    return {b: seq.count(b) for b in ["A", "C", "G", "T", "N"]}


def gc_percent(seq: str) -> float:
    seq = seq.upper()
    length = len(seq)
    if length == 0:
        return 0.0
    gc = seq.count("G") + seq.count("C")
    return (gc / length) * 100.0


_RC = str.maketrans({"A": "T", "T": "A", "C": "G", "G": "C", "N": "N"})


def reverse_complement(seq: str) -> str:
    return seq.upper().translate(_RC)[::-1]

