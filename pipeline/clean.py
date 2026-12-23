"""Run python -m pipeline.clean INPUT.zip NEW_PRIVATE_DIR [approved_quotes.csv].

Keep the ZIP, quotes and build folder outside the checkout. Quotes are an
optional reviewed staging table, never a substitute for the public raw files.
Columns: market,day,variety,low,modal,high (ISO dates, RED/RABI, INR/qtl).
Only supply one approved quote per market, day and variety.
"""
import re
import sys
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import duckdb
import pandas as pd

from pipeline.validate import BUY, FIELDS, _date, validate_archive


def identities(rows):
    """Q12: only a single purchase code per exact valid phone can fill a gap."""
    lookup = defaultdict(set)
    for code, phone in rows:
        if code and re.fullmatch(r"[6-9][0-9]{9}", phone):
            lookup[phone].add(code)
    return [code or (next(iter(lookup[p])) if len(lookup[p]) == 1 else None)
            for code, p in rows]


def stage(df):
    # No unrestricted strings cross this boundary. Nulls are not shared IDs.
    s = df[list(FIELDS)].apply(lambda col: col.str.strip().str.lower())
    buy = s.TYPE.isin(BUY)
    code = df.PARTY_CODE.str.strip().str.upper().where(buy, "")
    if not code.str.fullmatch(r"(?:F[0-9]{4})?").all():
        raise ValueError("Invalid member code")
    if not s.MARKET.isin({"", "chandwad centre", "deola centre", "umrane centre",
                          "chandwad", "lasalgaon", "lasalgaon apmc", "pimpalgaon",
                          "pimpalgaon baswant", "vashi", "direct (export)"}).all():
        raise ValueError("Review unrecognised venue")
    if (s.UNIT.isin(["bags", "gonya"]) &
            s.REMARKS.str.contains(r"\b\d+(?:[.,]\d+)?\s*k(?:gs?|ilos?|ilograms?)\b")).any():
        raise ValueError("Review nonstandard sack weight before rebuilding")
    village = s.VILLAGE.where(buy & s.VILLAGE.ne(""), None)
    labels = {v: f"V{i:03}" for i, v in enumerate(sorted(village.dropna().unique()), 1)}
    return pd.DataFrame({
        "source_file": df.source_file, "csv_record": df.csv_record.astype(int),
        "txn_day": s.TXN_DATE.map(_date), "pay_day": s.PAY_DATE.map(_date),
        "is_buy": buy, "member_code": identities(list(zip(code, s.MOBILE.where(buy, "")))),
        "village_id": village.map(labels), "venue": s.MARKET, "grade_label": s.GRADE,
        "crop": s.VARIETY, "unit_label": s.UNIT, "qty": s.QTY, "rate": s.RATE,
        "amount": s.AMOUNT, "chawl": s.CHAWL_NO.replace({"chawl-4": "c4", "": None}),
    })


def build(archive, destination, quotes=None):
    dest = Path(destination).resolve()
    root = Path(__file__).resolve().parents[1]
    if dest == root or root in dest.parents or dest.exists():
        raise ValueError("Use a new private path outside Git")
    with TemporaryDirectory(dir=dest.parent) as tmp:
        folder = Path(tmp)
        validate_archive(archive, folder)
        register = pd.read_csv(folder / "row_outcomes.csv")
        parts = []
        with ZipFile(archive) as z:
            for name in register.source_file.unique():
                with z.open(name) as f:
                    part = pd.read_csv(f, dtype=str, keep_default_na=False,
                                       skip_blank_lines=False, encoding="utf-8-sig")
                parts.append(part.assign(source_file=name, csv_record=range(2, len(part)+2)))
        joined = pd.concat(parts).merge(register, on=["source_file", "csv_record"],
                                        validate="1:1", how="outer", indicator=True)
        if not joined._merge.eq("both").all() or not joined.csv_record.eq(joined.source_row+1).all():
            raise ValueError("Unmatched record")
        safe = stage(joined.loc[joined.status.eq("loaded")])
        with duckdb.connect(str(folder / "clean.duckdb")) as db:
            db.register("safe_input", safe)
            db.execute("CREATE TABLE quotes (market VARCHAR, day DATE, variety VARCHAR,"
                       " low DECIMAL(16,4), modal DECIMAL(16,4), high DECIMAL(16,4),"
                       " PRIMARY KEY(market, day, variety))")
            if quotes:
                q = pd.read_csv(quotes, dtype=str)
                if list(q) != "market day variety low modal high".split() or q.isna().any().any():
                    raise ValueError("Check quote schema")
                if not (q.market.isin(["lasalgaon", "pimpalgaon"]) &
                        q.variety.isin(["RED", "RABI"]) &
                        q.day.str.fullmatch(r"\d{4}-\d{2}-\d{2}")).all():
                    raise ValueError("Check quote dimensions")
                db.register("reviewed", q)
                db.execute("INSERT INTO quotes SELECT * FROM reviewed")
                if db.sql("SELECT count(*) FROM quotes WHERE low<=0 OR low>modal OR modal>high").fetchone()[0]:
                    raise ValueError("Invalid price band")
            db.execute((root / "sql/01_clean_transactions.sql").read_text(encoding="utf-8"))
            if db.sql("SELECT count(*) FROM measures").fetchone()[0] != len(safe):
                raise ValueError("Quote join changed row count")
            db.table("measures").write_parquet(str(folder / "measures.parquet"))
        folder.rename(dest)


if __name__ == "__main__":
    try:
        build(*sys.argv[1:])
    except Exception:
        sys.exit("Build stopped. Check inputs, validation rules and private output path.")
