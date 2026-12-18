"""Rebuild the portfolio from the pinned September snapshot."""
from pathlib import Path
import hashlib
import sqlite3
import pandas as pd
from scipy.stats import chi2_contingency
from discovery import discover

OUT = Path("results")


def bridge(data, field):
    rows = data[["show_id", field]].dropna().copy()
    rows["label"] = rows.pop(field).str.split(",")
    rows = rows.explode("label")
    rows["label"] = rows.label.str.strip()
    rows = rows[rows.label.ne("")].drop_duplicates()
    rows["weight"] = 1 / rows.groupby("show_id").label.transform("size")
    return rows


def prepare():
    source = Path("data/netflix_titles.csv")
    if hashlib.sha256(source.read_bytes()).hexdigest() != "df1f4ad2027a5a14c3a33932ef0d4054565ff88adf92b7f263601b70fdc6f3f3":
        raise ValueError("Unexpected snapshot. Check the file before refreshing.")
    raw = pd.read_csv(source, keep_default_na=False)
    d = raw.copy()
    for col in d.select_dtypes("object"):
        d[col] = d[col].str.strip().replace({"": None})
    if d.show_id.isna().any() or not d.show_id.is_unique:
        raise ValueError("Missing or duplicate title key")
    missing = d.isna().sum()
    fix = d.duration.isna() & d.rating.str.fullmatch(r"\d+ min", na=False) & d.type.eq("Movie")
    d.loc[fix, "duration"] = d.loc[fix, "rating"]
    d.loc[fix, "rating"] = None
    pd.DataFrame({"missing_before": missing, "missing_after": d.isna().sum(),
                  "missing_pct": (100*d.isna().mean()).round(2)}).to_csv(OUT/"quality.csv", index_label="field")
    d.loc[fix, ["show_id","title","duration","date_added"]].to_csv(OUT/"repairs.csv",index=False)
    date = pd.to_datetime(d.date_added, format="%B %d, %Y")
    d["added_on"] = date.dt.strftime("%Y-%m-%d")
    d["added_year"] = date.dt.year.astype("Int64")
    d["year_gap"] = d.added_year - d.release_year
    d["minutes"] = d.duration.str.extract(r"^(\d+) min$")[0].astype("Int64")
    d["seasons"] = d.duration.str.extract(r"^(\d+) Seasons?$")[0].astype("Int64")
    return d.rename(columns={"type":"kind","rating":"maturity"})


def build():
    OUT.mkdir(exist_ok=True)
    d = prepare()
    tables = {name:bridge(d, field) for name,field in
              zip(["countries","genres","directors","actors"],["country","listed_in","director","cast"])}
    discover(d)
    tables["titles"] = d[["show_id","title","kind","release_year","added_on","added_year",
                          "year_gap","maturity","minutes","seasons","segment"]]
    with sqlite3.connect(":memory:") as db:
        for name,frame in tables.items():
            frame.to_csv(OUT/f"{name}.csv",index=False)
            frame.to_sql(name,db,index=False)
            keys = "show_id" if name=="titles" else "show_id,label"
            db.execute(f"CREATE UNIQUE INDEX ix_{name} ON {name}({keys})")
        db.executescript(Path("sql/portfolio.sql").read_text())
        for view,sort in dict(annual="1",geography="2 DESC,1",leading_genres="1,4,2",
                              comparable="1,2",monthly="1").items():
            pd.read_sql(f"SELECT * FROM {view} ORDER BY {sort}",db).to_csv(OUT/f"{view}.csv",index=False)
        with sqlite3.connect("catalog.sqlite") as target:
            db.backup(target)
    subset = d[d.added_year.isin([2019,2020])]
    test = chi2_contingency(pd.crosstab(subset.added_year,subset.kind),correction=False)
    pd.DataFrame([dict(chi_square=test.statistic,p_value=test.pvalue,
                       cramers_v=(test.statistic/len(subset))**.5)]).to_csv(OUT/"mix_test.csv",index=False)
    for field in ["minutes","seasons","year_gap"]:
        d.groupby("kind")[field].describe().dropna(how="all").to_csv(OUT/f"{field}.csv")
    from publish import publish
    publish(d)


if __name__ == "__main__":
    build()
