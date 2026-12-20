
"""First-slice checks for one monthly raw DataFrame, read as strings.

Call inspect_month(frame, '2026-04') in restricted memory. Add a safe file
ID to the returned source ordinals before combining monthly outputs.
No raw values, paths or personal fields are returned. Review flags do not
by themselves reject a row. This module does not modify public prices.
"""

from datetime import datetime
from pathlib import Path
from zipfile import ZipFile
from collections import Counter

import pandas as pd


FIELDS = (
    "TXN_NO TXN_DATE TYPE PARTY_CODE PARTY_NAME MOBILE VILLAGE "
    "VARIETY GRADE QTY UNIT RATE AMOUNT MARKET PAY_DATE REMARKS CHAWL_NO"
).split()

BUY = {"purchase", "pur", "kharedi"}
SELL = {"sale", "vikri"}

VARIETIES = {
    "red", "lal", "kharif red", "rabi",
    "unhal", "unhali", "summer", "garva"
}

GRADES = {
    "a", "a grade", "super", "gola", "55mm+",
    "b", "b grade", "golta", "medium",
    "c", "chhatan", "golti", "small"
}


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

    if (
        not "2025-12" <= month <= "2026-11"
        or pd.Period(month, "M").strftime("%Y-%m") != month
    ):
        raise ValueError("Month outside review period")

    if frame.empty:
        raise ValueError("Empty monthly input")

    raw = frame[FIELDS].reset_index(drop=True)

    s = (
        raw.astype("string")
        .fillna("")
        .apply(lambda c: c.str.strip().str.lower())
    )

    buy = s.TYPE.isin(BUY)
    day = s.TXN_DATE.map(_date)
    pay = s.PAY_DATE.map(_date)

    missing_code = buy & s.PARTY_CODE.eq("")
    marker = r"\b(?:test|demo|dummy|sample)\b"

    centre = s.MARKET.str.removesuffix(" centre")

    venues = {
        "direct (export)", "lasalgaon apmc", "lasalgaon",
        "pimpalgaon", "pimpalgaon baswant", "vashi", "chandwad"
    }

    flags = {
        "TXN_NO": s.TXN_NO.eq("") | s.TXN_NO.duplicated(keep=False),

        "TXN_DATE": day.map(
            lambda d: not d or d.strftime("%Y-%m") != month
        ),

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

        "MARKET": (
            buy & ~centre.isin({"deola", "umrane", "chandwad"})
        ) | (
            ~buy & ~s.MARKET.isin(venues)
        ),

        "PAY_DATE": pd.Series([
            bool(
                (b or value)
                and (not p or (d is not None and p < d))
            )
            for b, value, p, d in zip(buy, s.PAY_DATE, pay, day)
        ]),

        "REMARKS": s.REMARKS.str.contains(marker),

        "CHAWL_NO": ~s.CHAWL_NO.isin(
            {"", "c1", "c2", "c3", "c4", "chawl-4"}
        ),
    }

    duplicate = raw.duplicated(keep="first")

    test = (
        flags["PARTY_NAME"]
        | flags["REMARKS"]
        | s.PARTY_CODE.str.contains(marker)
    )

    output = []

    for i in raw.index:
        reasons = []

        if duplicate.at[i]:
            reasons.append("exact_duplicate")

        if test.at[i]:
            reasons.append("test_marker")

        review = [
            field for field in FIELDS
            if flags[field].at[i]
        ]

        output.append({
            "source_row": i + 1,
            "set_aside": reasons,
            "review": review,
        })

    counts = {
        field: int(flags[field].sum())
        for field in FIELDS
    }

    check_counts(counts, len(raw))

    return counts, output


def check_counts(counts, n_rows):
    """Pandera gate on safe aggregates, never raw personal data."""

    import pandera.pandas as pa

    schema = pa.DataFrameSchema({
        col: pa.Column(
            int,
            checks=pa.Check.in_range(0, n_rows)
        )
        for col in FIELDS
    }, strict=True)

    schema.validate(pd.DataFrame([counts]))


def load_month(
    source,
    month,
    *,
    encoding=None,
    skip_blank_lines=True,
):
    """Load and validate one monthly CSV; emit only safe counts."""

    if isinstance(source, pd.DataFrame):
        raw = source
    else:
        raw = pd.read_csv(
            source,
            dtype=str,
            keep_default_na=False,
            encoding=encoding,
            skip_blank_lines=skip_blank_lines,
        )

    counts, register = inspect_month(raw, month)

    for field, flagged in counts.items():
        print(
            f"{month} {field}: "
            f"{flagged} flagged of {len(register)}"
        )

    return counts, register

def write_outcomes(register, totals, dest):
    """Reconcile every raw record without exporting transaction values.

    source_row is the one-based data ordinal used by exceptions.csv.
    csv_record counts the header as record 1 for the raw loader.
    No corrections are applied to inputs at this stage.
    """
    import duckdb

    reports = register.copy()
    reports["csv_record"] = reports.source_row + 1
    reports["status"] = reports.reason.ne("").map(
        {True: "set aside", False: "loaded"}
    )
    reasons = {
        "exact_duplicate": "Exact copy of an earlier transaction",
        "test_marker": "Test or demo marker in source data",
    }
    reports["reason"] = reports.reason.map(
        lambda value: " | ".join(reasons[key] for key in value.split("|") if key)
    )
    monthly = pd.DataFrame(totals)[["source_file", "received", "set_aside"]]
    with duckdb.connect(":memory:") as db:
        db.register("monthly", monthly)
        db.register("outcomes", reports)
        counts = db.execute("""
            WITH raw_keys AS (
                SELECT source_file, i AS source_row FROM monthly,
                    LATERAL range(1, received + 1) AS records(i)
            )
            SELECT source_file, count(*) AS received,
                count(*) FILTER (WHERE status = 'loaded') AS loaded,
                count(*) FILTER (WHERE status = 'loaded with correction') AS corrected,
                count(*) FILTER (WHERE status = 'set aside') AS set_aside
            FROM raw_keys LEFT JOIN outcomes USING (source_file, source_row)
            GROUP BY source_file ORDER BY source_file
        """).df()
    expected = monthly.sort_values("source_file").reset_index(drop=True)
    if (
        not counts[["source_file", "received", "set_aside"]].equals(expected)
        or not (counts.loaded + counts.corrected + counts.set_aside).equals(counts.received)
        or reports.loc[reports.status == "set aside", "reason"].eq("").any()
    ):
        raise ValueError("Incomplete raw row outcomes")

    reports.to_csv(dest / "row_outcomes.csv", index=False)
    reports[reports.status == "set aside"].to_csv(dest / "set_aside.csv", index=False)
    counts.to_csv(dest / "outcome_counts.csv", index=False)


def validate_archive(archive, output):
    """Validate twelve monthly inputs and write safe reports."""

    months = ["2025-12"] + [
        f"2026-{i:02d}" for i in range(1, 12)
    ]

    expected = {
        f"GVFPC_txn_{m.replace('-', '_')}.csv": m
        for m in months
    }

    totals = []
    lines = []
    seen = set()

    with ZipFile(archive) as z:
        files = [
            f for f in z.namelist()
            if f.lower().endswith(".csv")
        ]

        if Counter(files) != Counter(expected.keys()):
            raise ValueError(
                "Missing, repeated or unexpected monthly file"
            )

        for filename, month in expected.items():
            try:
                with z.open(filename) as stream:
                    frame = pd.read_csv(
                        stream,
                        dtype=str,
                        keep_default_na=False,
                        skip_blank_lines=False,
                        encoding="utf-8-sig",
                    )

                counts, rows = load_month(frame, month)

            except Exception:
                raise ValueError(
                    f"{filename}: input or schema failure"
                ) from None

            stop = (
                "TXN_DATE", "TYPE", "VARIETY", "GRADE",
                "UNIT", "CHAWL_NO", "QTY", "RATE", "AMOUNT"
            )

            if any(counts[k] for k in stop):
                raise ValueError(
                    f"{filename}: blocking field checks failed"
                )

            excluded = 0

            for item, key in zip(
                rows,
                frame[FIELDS].itertuples(index=False, name=None),
                strict=True,
            ):
                reasons = list(item["set_aside"])

                if key in seen and "exact_duplicate" not in reasons:
                    reasons.append("exact_duplicate")

                seen.add(key)
                excluded += bool(reasons)

                lines.append((
                    filename,
                    item["source_row"],
                    "|".join(reasons),
                    "|".join(item["review"]),
                ))

            totals.append({
                "source_file": filename,
                "received": len(frame),
                "kept_for_processing": len(frame) - excluded,
                "set_aside": excluded,
                **counts,
            })

    register = pd.DataFrame(
        lines,
        columns=[
            "source_file",
            "source_row",
            "reason",
            "review_fields",
        ],
    )

    if (
        register.duplicated(["source_file", "source_row"]).any()
        or len(register) != sum(
            item["received"] for item in totals
        )
    ):
        raise ValueError("Source row reconciliation failed")

    dest = Path(output)
    dest.mkdir(parents=True, exist_ok=True)

    write_outcomes(register, totals, dest)

    pd.DataFrame(totals).to_csv(
        dest / "column_checks.csv",
        index=False,
    )

    register[register.reason != ""].to_csv(
        dest / "exceptions.csv",
        index=False,
    )

    return totals

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Validate the first-slice transaction ZIP"
    )

    parser.add_argument("archive")
    parser.add_argument(
        "--output",
        default="data/validation",
    )

    args = parser.parse_args()

    validate_archive(args.archive, args.output)
