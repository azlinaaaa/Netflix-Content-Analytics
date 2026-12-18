from pathlib import Path
import json
import pandas as pd


def publish(d):
    idx = dict(zip(d.show_id, range(len(d))))
    links = [[] for _ in idx]
    for seed,match,score in pd.read_csv("results/neighbors.csv").values:
        links[idx[seed]].append([idx[match],score])
    def split(value):
        return list(dict.fromkeys(x.strip() for x in (value or "").split(",") if x.strip()))
    rows = [[r.kind,split(r.country),split(r.listed_in),
             "Undated" if pd.isna(r.added_year) else str(r.added_year),
             r.maturity or "Unclassified",f"{r.title} ({r.release_year})"] for r in d.itertuples()]
    payload = json.dumps([rows,links],ensure_ascii=False).replace("<",r"\u003c")
    Path("Dashboard.html").write_text(Path("dashboard.template").read_text(encoding="utf8").replace("PAYLOAD",payload),encoding="utf8")
