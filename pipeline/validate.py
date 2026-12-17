"""First-slice checks for one monthly raw DataFrame, read as strings.

Call inspect_month(frame, '2026-04') in restricted memory. Add a safe file
ID to the returned source ordinals before combining monthly outputs.
No raw values, paths or personal fields are returned. Review flags do not
by themselves reject a row. This module does not modify public prices.
"""
from datetime import datetime
import pandas as pd

FIELDS = ("TXN_NO TXN_DATE TYPE PARTY_CODE PARTY_NAME MOBILE VILLAGE "
          "VARIETY GRADE QTY UNIT RATE AMOUNT MARKET PAY_DATE REMARKS CHAWL_NO").split()
BUY = {"purchase", "pur", "kharedi"}
SELL = {"sale", "vikri"}
VARIETIES = {"red", "lal", "kharif red", "rabi", "unhal", "unhali", "summer", "garva"}
GRADES = {"a", "a grade", "super", "gola", "55mm+", "b", "b grade", "golta",
          "medium", "c", "chhatan", "golti", "small"}


def _date(value):
    for fmt in ("%d-%m-%Y", "%d/%m/%y", "%d-%b-%y", "%Y-%m-%d"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            pass
    return None


def _positive(series):
    numbers = pd.to_numeric(series, errors="coerce")
    return (numbers.gt(0) & numbers.lt(float("inf"))).fillna(False)


def inspect_month(frame, month):
    """Return safe per-field counts and per-row flags. Ordinals start at 1."""
    if sorted(frame.columns) != sorted(FIELDS):
        raise ValueError("Expected exactly the 17 transaction fields")
    if not "2025-12" <= month <= "2026-11" or pd.Period(month, "M").strftime("%Y-%m") != month:
        raise ValueError("Month outside review period")
    if frame.empty:
        raise ValueError("Empty monthly input")
    raw = frame[FIELDS].reset_index(drop=True)
    s = raw.astype("string").fillna("").apply(lambda c: c.str.strip().str.lower())
    buy = s.TYPE.isin(BUY)
    day = s.TXN_DATE.map(_date)
    pay = s.PAY_DATE.map(_date)
    missing_code = buy & s.PARTY_CODE.eq("")
    marker = r"\b(?:test|demo|dummy|sample)\b"
    centre = s.MARKET.str.removesuffix(" centre")
    venues = {"direct (export)", "lasalgaon apmc", "lasalgaon", "pimpalgaon",
              "pimpalgaon baswant", "vashi", "chandwad"}
    flags = {
        "TXN_NO": s.TXN_NO.eq("") | s.TXN_NO.duplicated(keep=False),
        "TXN_DATE": day.map(lambda d: not d or d.strftime("%Y-%m") != month),
        "TYPE": ~s.TYPE.isin(BUY | SELL),
        "PARTY_CODE": missing_code,
        "PARTY_NAME": s.PARTY_NAME.str.contains(marker),
        "MOBILE": missing_code & ~s.MOBILE.str.contains(r"\d"),
        "VILLAGE": buy & s.VILLAGE.eq(""),
        "VARIETY": ~s.VARIETY.isin(VARIETIES),
        "GRADE": ~s.GRADE.isin(GRADES),
        "QTY": ~_positive(s.QTY),
        "UNIT": ~s.UNIT.isin({"kg", "qtl", "bags", "gonya"}),
        "RATE": ~_positive(s.RATE),
        "AMOUNT": ~_positive(s.AMOUNT),
        "MARKET": (buy & ~centre.isin({"deola", "umrane", "chandwad"})) |
                  (~buy & ~s.MARKET.isin(venues)),
        "PAY_DATE": pd.Series([bool((b or value) and
                               (not p or (d is not None and p < d)))
                               for b, value, p, d in zip(buy, s.PAY_DATE, pay, day)]),
        "REMARKS": s.REMARKS.str.contains(marker),
        "CHAWL_NO": ~s.CHAWL_NO.isin({"", "c1", "c2", "c3", "c4", "chawl-4"}),
    }
    duplicate = raw.duplicated(keep="first")
    test = flags["PARTY_NAME"] | flags["REMARKS"] | s.PARTY_CODE.str.contains(marker)
    output = []
    for i in raw.index:
        reasons = []
        if duplicate.at[i]:
            reasons.append("exact_duplicate")
        if test.at[i]:
            reasons.append("test_marker")
        review = [field for field in FIELDS if flags[field].at[i]]
        output.append({"source_row": i + 1, "set_aside": reasons, "review": review})
    counts = {field: int(flags[field].sum()) for field in FIELDS}
    check_counts(counts, len(raw))
    return counts, output


def check_counts(counts, n_rows):
    """Pandera gate on safe aggregates, never raw personal data."""
    import pandera.pandas as pa
    schema = pa.DataFrameSchema({
        col: pa.Column(int, checks=pa.Check.in_range(0, n_rows)) for col in FIELDS
    }, strict=True)
    schema.validate(pd.DataFrame([counts]))

def load_month(stream, month):
    """Use a restricted CSV stream. Emit only field names and flag counts."""
    raw = pd.read_csv(stream, dtype=str, keep_default_na=False)
    counts, register = inspect_month(raw, month)
    for field, flagged in counts.items():
        print(f"{month} {field}: {flagged} flagged of {len(register)}")
    return counts, register
