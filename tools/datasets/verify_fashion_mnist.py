#!/usr/bin/env python3
"""Download and validate official Fashion-MNIST IDX archives using Python stdlib only."""
from __future__ import annotations
import argparse, collections, gzip, hashlib, json, struct, sys, time, urllib.error, urllib.request
from datetime import datetime, timezone
from pathlib import Path
SOURCE_COMMIT="b2617bb6d3ffa2e429640350f613e3291e10b141"
BASE=f"https://raw.githubusercontent.com/zalandoresearch/fashion-mnist/{SOURCE_COMMIT}/data/fashion/"
CLASSES=["T-shirt/top","Trouser","Pullover","Dress","Coat","Sandal","Shirt","Sneaker","Bag","Ankle boot"]
FILES={
"train_images":("train-images-idx3-ubyte.gz","8d4fb7e6c68d591d4c3dfef9ec88bf0d","images",60000),
"train_labels":("train-labels-idx1-ubyte.gz","25c81989df183df01b3e8a0aad5dffbe","labels",60000),
"test_images":("t10k-images-idx3-ubyte.gz","bef4ecab320f06d8554ea6380940ec79","images",10000),
"test_labels":("t10k-labels-idx1-ubyte.gz","bb300cfdad3c16e7a12a480ee83cd310","labels",10000)}
def download(url,dest):
    last=None
    for attempt in range(1,4):
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"MLForge-dataset-verifier/1.0"})
            total=0
            with urllib.request.urlopen(req,timeout=60) as response, dest.open("wb") as out:
                if response.status!=200: raise RuntimeError(f"HTTP {response.status}")
                while chunk:=response.read(1024*1024):
                    total+=len(chunk)
                    if total>30*1024*1024: raise RuntimeError("Archive exceeds 30 MiB limit")
                    out.write(chunk)
            if not total: raise RuntimeError("Empty download")
            return total
        except (OSError,urllib.error.URLError,RuntimeError) as exc:
            last=exc; dest.unlink(missing_ok=True)
            if attempt<3: time.sleep(attempt*2)
    raise RuntimeError(f"Download failed after 3 attempts: {last}") from last
def images(path,expected):
    with gzip.open(path,"rb") as f:
        h=f.read(16)
        if len(h)!=16: raise ValueError(f"{path.name}: truncated image header")
        magic,count,rows,cols=struct.unpack(">IIII",h)
        if magic!=2051: raise ValueError(f"{path.name}: image magic must be 2051")
        if (count,rows,cols)!=(expected,28,28): raise ValueError(f"{path.name}: invalid image dimensions/count")
        payload=f.read(count*rows*cols)
        if len(payload)!=count*rows*cols or f.read(1): raise ValueError(f"{path.name}: invalid image payload length")
    return {"magic":magic,"count":count,"rows":rows,"columns":cols,"payload_bytes":len(payload)}
def labels_file(path,expected):
    with gzip.open(path,"rb") as f:
        h=f.read(8)
        if len(h)!=8: raise ValueError(f"{path.name}: truncated label header")
        magic,count=struct.unpack(">II",h)
        if magic!=2049 or count!=expected: raise ValueError(f"{path.name}: invalid label header")
        values=f.read(count)
        if len(values)!=count or f.read(1): raise ValueError(f"{path.name}: invalid label payload length")
    dist=collections.Counter(values); per=expected//10
    if set(dist)!=set(range(10)) or any(dist[i]!=per for i in range(10)):
        raise ValueError(f"{path.name}: unexpected class distribution {dict(dist)}")
    return {"magic":magic,"count":count,"label_min":min(values),"label_max":max(values),
            "class_distribution":{str(i):dist[i] for i in range(10)}}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--download-dir",type=Path,required=True); p.add_argument("--report-path",type=Path,required=True)
    a=p.parse_args(); a.download_dir.mkdir(parents=True,exist_ok=True); a.report_path.parent.mkdir(parents=True,exist_ok=True)
    report={"dataset":"Fashion-MNIST","status":"running","verified_at_utc":datetime.now(timezone.utc).isoformat(),
      "source":{"repository":"https://github.com/zalandoresearch/fashion-mnist","commit":SOURCE_COMMIT,
        "download_base":BASE,"license":"MIT as published upstream","copyright":"Copyright (c) 2017 Zalando SE",
        "paper":"Xiao, Rasul, Vollgraf (2017), arXiv:1708.07747"},
      "expected":{"train_examples":60000,"test_examples":10000,"image_shape":[28,28],"channels":1,"classes":CLASSES},
      "files":{},"checks":{}}
    try:
        for key,(name,md5,kind,count) in FILES.items():
            path=a.download_dir/name; url=BASE+name; size=download(url,path)
            digest=hashlib.md5(path.read_bytes()).hexdigest()
            if digest!=md5: raise ValueError(f"{name}: MD5 mismatch, expected {md5}, got {digest}")
            parsed=images(path,count) if kind=="images" else labels_file(path,count)
            report["files"][key]={"filename":name,"url":url,"compressed_bytes":size,"md5":digest,"md5_matches_upstream":True,"idx":parsed}
        ti,tl,vi,vl=(report["files"][k]["idx"]["count"] for k in ("train_images","train_labels","test_images","test_labels"))
        report["checks"]={"all_four_downloads_succeeded":True,"all_four_upstream_md5_checks_passed":True,
          "idx_image_headers_valid":True,"idx_label_headers_valid":True,"image_dimensions_are_28x28":True,
          "label_range_is_0_to_9":True,"train_image_label_counts_match":ti==tl,"test_image_label_counts_match":vi==vl,
          "official_train_test_counts_preserved":ti==60000 and vi==10000,"balanced_classes_verified_in_both_splits":True,
          "train_and_test_use_separate_official_archives":True}
        if not all(report["checks"].values()): raise ValueError("One or more acceptance checks failed")
        report["status"]="passed"; report["summary"]="All four official archives downloaded and validated: 70,000 examples, 28x28 grayscale images, labels 0-9, official 60k/10k split."
    except Exception as exc:
        report["status"]="failed"; report["error"]=f"{type(exc).__name__}: {exc}"; print(report["error"],file=sys.stderr)
    finally:
        a.report_path.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
        print(json.dumps(report,indent=2,sort_keys=True))
    return 0 if report["status"]=="passed" else 1
if __name__=="__main__": raise SystemExit(main())
