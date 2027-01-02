"""First-slice check. Use python -m scripts.november <Lasalgaon> <Pimpalgaon> <missing> <private ZIP>.
Print only counts. Never submit private files to Git or CI.
"""
import sys
import io
from hashlib import sha256
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
import pandas as pd

from pipeline.clean import build
from scripts.check_market_sources import EXPECTED


def require(condition, rule):
    if not condition:
        raise ValueError(rule)


def original(path, digest):
    # Git text views can strip the last blank line and convert CRLF to LF.
    # Never change a field or write back. Accept only the exact recorded digest.
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() == digest:
        return raw
    lines = raw.replace(b"\r\n", b"\n").rstrip(b"\n")
    restored = lines.replace(b"\n", b"\r\n") + b"\r\n\r\n"
    require(sha256(restored).hexdigest() == digest, "source fingerprint")
    return restored


def prices(files, missing_path):
    expected_missing = set()
    rows = []
    days = set(pd.date_range("2025-12-01", "2026-11-30"))
    for path, (market, digest), size in zip(files, EXPECTED.items(), (333, 370), strict=True):
        df = pd.read_csv(io.BytesIO(original(path, digest)), skiprows=1, thousands=",")
        name = "APMC " + market
        for field, value in {"Market": name, "District": "Nashik", "State/UT": "Maharashtra",
                             "Commodity": "Onion", "Price Unit": "Rs./Quintal",
                             "Arrival Unit": "Metric Tonnes"}.items():
            require(df[field].str.strip().eq(value).all(), "scope or units")
        df["day"] = pd.to_datetime(df["Arrival Date"], format="%d-%m-%Y")
        require(len(df) == size and set(df.day) <= days, "calendar")
        require(not df.duplicated(["day", "Variety"]).any(), "ambiguous band")
        low, mid, high = (df[col+" Price"] for col in ("Min", "Modal", "Max"))
        require(((low > 0) & (low <= mid) & (mid <= high)).all(), "band order")
        require((df["Arrival Quantity"] >= 0).all(), "arrivals")
        expected_missing.update((name, d.strftime("%Y-%m-%d")) for d in days - set(df.day))
        nov = df.loc[df.day.dt.strftime("%Y-%m") == "2026-11"].copy()
        print(market, "rows", size, "days", df.day.nunique(), "November", len(nov))
        nov["market"] = market.split()[0].lower()
        nov["variety"] = nov.Variety.map({"Red": "RED", "Unhali": "RABI"})
        rows.append(nov.rename(columns={"Min Price": "low", "Modal Price": "modal",
                                        "Max Price": "high"}))
    missing = pd.read_csv(missing_path)
    require(len(missing) == len(expected_missing) and
            set(zip(missing.Market, missing["Missing Date"])) == expected_missing, "missing dates")
    return pd.concat(rows, ignore_index=True)


def run(table, archive, folder, allow_faq=False):
    accepted = table.Grade.isin(["Local", "FAQ"] if allow_faq else ["Local"])
    quotes = table.loc[accepted & table.variety.notna(), "market day variety low modal high".split()]
    csv = folder / "quotes.csv"
    quotes.to_csv(csv, index=False)
    with redirect_stdout(io.StringIO()):
        build(archive, folder / "out", csv)
    with duckdb.connect(str(folder / "out/clean.duckdb"), read_only=True) as db:
        totals = db.sql("SELECT count(*), count(DISTINCT (source_file,csv_record)) FROM measures")
        require(totals.fetchone() == (3679, 3679), "retained keys")
        q = db.sql("SELECT * FROM measures WHERE txn_day BETWEEN '2026-11-01' AND '2026-11-30'").df()
        require(len(q) == 225 and not q.duplicated(["source_file", "csv_record"]).any(), "November keys")
        require(q.is_buy.sum() == 191, "purchase total")
        print("Eligible bands", len(quotes), "FAQ included", allow_faq)
        print(q.groupby("is_buy").benchmark.agg(["size", "count"]))
        market = q.sale_market.mask(q.is_buy | q.sale_market.eq("direct (export)"), "lasalgaon")
        dates = set(zip(table.market, table.day))
        reason = []
        for key, day, variety, value in zip(market, q.txn_day, q.variety, q.benchmark):
            if pd.notna(value):
                reason.append("matched")
            elif key not in ("lasalgaon", "pimpalgaon"):
                reason.append("outside scope")
            elif (key, day) not in dates:
                reason.append("no market date")
            elif ((table.market == key) & (table.day == day) &
                  (table.variety == variety) & (table.Grade == "FAQ")).any():
                reason.append("FAQ withheld")
            else:
                reason.append("no eligible variety")
        print(pd.Series(reason).value_counts().to_string())
        return q


def main(args):
    if len(args) != 4:
        raise SystemExit(__doc__)
    data = prices(args[:2], args[2])
    for flag in (False, True):
        print("Sensitivity only" if flag else "Local only")
        with TemporaryDirectory() as tmp:
            run(data, args[3], Path(tmp), flag)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Exception:
        sys.exit("Check failed. Verify source digests, fields, dates and input archive privately.")
