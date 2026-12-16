"""First-look profile of the Girna Valley files. Prints counts only, never names or phone numbers."""
import sys, glob, os, re
import pandas as pd

if len(sys.argv) != 2:
    raise SystemExit("Usage: python scripts/profile.py CSV_DIRECTORY")
folder = sys.argv[1]
frames = []
for f in sorted(glob.glob(os.path.join(folder, "*.csv"))):
    d = pd.read_csv(f, dtype=str, keep_default_na=False)
    d["_file"] = os.path.basename(f)
    frames.append(d)
if len(frames) != 12 or any(not f.columns.equals(frames[0].columns) for f in frames):
    raise SystemExit("Expected twelve monthly files with matching columns")
df = pd.concat(frames, ignore_index=True)
cols = [c for c in df.columns if c != "_file"]

print("rows per file:", df.groupby("_file").size().to_dict())
print("total:", len(df), "| columns:", cols)

def s(c): return df[c].str.strip()

dup_mask = df.duplicated(subset=cols, keep="first")
print("exact duplicate extra rows:", int(dup_mask.sum()))
tx = df.loc[~dup_mask, "TXN_NO"].value_counts()
print("TXN_NO repeated after removing exact dups:", int((tx > 1).sum()), "numbers,", int(tx[tx > 1].sum()), "rows")

if not s("TYPE").str.lower().isin(["purchase","pur","kharedi","sale","vikri"]).all():
    raise SystemExit("Unknown transaction type")
is_sale = s("TYPE").str.lower().isin(["sale", "vikri"])
print("TYPE unknown:", int((~s("TYPE").str.lower().isin(["sale", "vikri", "purchase", "pur", "kharedi"])).sum()))
print("purchases:", int((~is_sale).sum()), "sales:", int(is_sale.sum()))
for c in ["UNIT", "GRADE", "VARIETY", "CHAWL_NO"]:
    print(c, "distinct:", s(c).nunique(), "blank:", int((s(c) == "").sum()))
print("MARKET purchases blank:", int(((s("MARKET") == "") & ~is_sale).sum()))
print("MARKET sales blank:", int(((s("MARKET") == "") & is_sale).sum()))
print("villages:", s("VILLAGE").replace("", "(blank)").nunique(), "blank village:", int((s("VILLAGE") == "").sum()))
print("PARTY_CODE blank (purchases):", int(((s("PARTY_CODE") == "") & ~is_sale).sum()), "| all rows:", int((s("PARTY_CODE") == "").sum()))
print("member codes (purchases):", s("PARTY_CODE")[~is_sale & (s("PARTY_CODE") != "")].nunique())
test = (df["PARTY_NAME"] + " " + df["REMARKS"] + " " + df["PARTY_CODE"]).str.contains(r"test|demo|dummy", case=False)
print("test rows:", int(test.sum()))
print("REMARKS nonblank:", int((s("REMARKS") != "").sum()))

MON = dict(jan=1,feb=2,mar=3,apr=4,may=5,jun=6,jul=7,aug=8,sep=9,oct=10,nov=11,dec=12)
def pdate(x):
    x = x.strip()
    if m := re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", x): return pd.Timestamp(int(m[1]), int(m[2]), int(m[3]))
    if m := re.fullmatch(r"(\d{2})-(\d{2})-(\d{4})", x): return pd.Timestamp(int(m[3]), int(m[2]), int(m[1]))
    if m := re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{2})", x): return pd.Timestamp(2000+int(m[3]), int(m[2]), int(m[1]))
    if m := re.fullmatch(r"(\d{1,2})-([A-Za-z]{3})-(\d{2})", x): return pd.Timestamp(2000+int(m[3]), MON[m[2].lower()], int(m[1]))
    return pd.NaT
def fmt(x):
    x = x.strip()
    if not x: return "blank"
    for name, rx in [("yyyy-mm-dd", r"\d{4}-\d{2}-\d{2}"), ("dd-mm-yyyy", r"\d{2}-\d{2}-\d{4}"), ("dd/mm/yy", r"\d{1,2}/\d{1,2}/\d{2}"), ("d-Mon-yy", r"\d{1,2}-[A-Za-z]{3}-\d{2}")]:
        if re.fullmatch(rx, x): return name
    return "other"
print("TXN_DATE formats:", df["TXN_DATE"].map(fmt).value_counts().to_dict())
print("PAY_DATE formats:", df["PAY_DATE"].map(fmt).value_counts().to_dict())
td = df["TXN_DATE"].map(pdate); pdt = df["PAY_DATE"].map(pdate)
print("unparsed TXN_DATE:", int(td.isna().sum()), "| range:", td.min().date(), "to", td.max().date())
if (pdt.isna() & s("PAY_DATE").ne("")).any() or td.isna().any():
    raise SystemExit("Unparsed date")
# does the date fall in the file's month?
fm = df["_file"].str.extract(r"(\d{4})_(\d{2})").astype(int)
off = ~((td.dt.year == fm[0]) & (td.dt.month == fm[1]))
print("rows whose date is outside their file's month:", int(off.sum()))
pur = ~is_sale
days = (pdt - td).dt.days
print("purchases: blank PAY_DATE:", int((pur & pdt.isna()).sum()), "| paid before purchase:", int((pur & (days < 0)).sum()),
      "| within 7 days:", int((pur & days.between(0, 7)).sum()), "| over 7:", int((pur & (days > 7)).sum()))

qty = pd.to_numeric(df["QTY"], errors="coerce"); rate = pd.to_numeric(df["RATE"], errors="coerce"); amt = pd.to_numeric(df["AMOUNT"], errors="coerce")
print("non-numeric QTY/RATE/AMOUNT:", int(qty.isna().sum()), int(rate.isna().sum()), int(amt.isna().sum()))
print("non-positive QTY/RATE/AMOUNT:", int((qty <= 0).sum()), int((rate <= 0).sum()), int((amt <= 0).sum()))
u = s("UNIT").str.lower()
if not u.isin(["qtl","kg","bags","gonya"]).all():
    raise SystemExit("Unknown unit")
qtl = qty.where(u == "qtl", qty / 100).where(~u.isin(["bags", "gonya"]), qty * 0.5)
deola = pur & u.eq("gonya") & s("MARKET").str.lower().eq("deola centre")
qtl.loc[deola] = qty[deola] * 0.45
print("Deola Gonya purchases:", int(deola.sum()), "unknown centre Gonya purchases:", int((pur & u.eq("gonya") & s("MARKET").eq("")).sum()))
rq = rate.where(rate >= 100, rate * 100)
print("rate under 100:", int((rate < 100).sum()))
from decimal import Decimal as D
# Compare exact decimal amounts before rounding. Keep the raw population.
bands = [0, 0, 0, 0]
for q, unit, price, amount, special in zip(s("QTY"), u, s("RATE"), s("AMOUNT"), deola):
    q, price, amount = map(D, (q, price, amount))
    if not all(x.is_finite() and x > 0 for x in (q, price, amount)):
        raise SystemExit("Invalid numeric value")
    factor = {"qtl": D(1), "kg": D(".01"), "bags": D(".5"), "gonya": D(".5")}[unit]
    if special:
        factor = D(".45")
    expected = q * factor * (price * 100 if price < 100 else price)
    diff = abs(expected - amount)
    index = 0 if not diff else 1 if diff <= expected * D(".005") else 2 if diff <= expected * D(".01") else 3
    bands[index] += 1
print("exact, (0,0.5%], (0.5%,1%], above 1%:", bands)
print("rate range Rs/qtl after rule 2: purchases", rq[pur].min(), "-", rq[pur].max(), "| sales", rq[is_sale].min(), "-", rq[is_sale].max())
