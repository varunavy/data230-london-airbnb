"""Prepare a compact dashboard extract; preserve observed prices without imputation."""
import argparse
import hashlib
import json
from pathlib import Path
import pandas as pd


def prepare(source, destination):
    columns=["id","top_rating","neighbourhood_cleansed","room_type",
             "calculated_host_listings_count","number_of_reviews","n_amenities",
             "minimum_nights_c","availability_365","price"]
    frame=pd.read_csv(source,usecols=columns,dtype={"id":"string"})
    if len(frame)!=70708 or frame.top_rating.sum()!=39635 or not frame.id.is_unique:
        raise ValueError("This does not match the approved June rated population.")
    frame["observed_price_gbp"]=pd.to_numeric(frame.pop("price").str.replace(r"[$,]","",regex=True),errors="coerce")
    if frame.observed_price_gbp.isna().sum()!=22038:
        raise ValueError("Observed-price coverage does not match the approved June file.")
    destination=Path(destination);destination.mkdir(parents=True,exist_ok=True)
    target=destination/"dashboard_listings.csv.gz"
    frame.to_csv(target,index=False,compression={"method":"gzip","mtime":0})
    def digest(path):
        h=hashlib.sha256()
        with open(path,"rb") as f:
            for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
        return h.hexdigest()
    manifest={"source_file":Path(source).name,"source_sha256":digest(source),
              "extract_sha256":digest(target),"rows":len(frame),"columns":list(frame),
              "top_rated":int(frame.top_rating.sum()),"missing_observed_price":int(frame.observed_price_gbp.isna().sum()),
              "scope":"June 2026 rated listings; deterministic descriptive extract, no ML predictions"}
    (destination/"provenance.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print(f"Prepared {target}: {len(frame):,} rows; {target.stat().st_size/1024/1024:.2f} MB")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("source",help="Priya's listings_clean_eda.csv.gz")
    parser.add_argument("--output",default=str(Path(__file__).parent/"data"))
    args=parser.parse_args()
    prepare(args.source,args.output)
