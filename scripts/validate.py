#!/usr/bin/env python3
"""Validate data/error_codes.csv and data/error_codes.json against the schema in SCHEMA.md. Exit code 1 on any problem."""
import csv, json, re, sys, pathlib
D = pathlib.Path(__file__).resolve().parent.parent / "data"
COLS = ["brand", "appliance_type", "model", "code", "meaning", "causes", "recommended_actions", "source_url", "source_language", "confidence", "models"]
TYPES = {"washing machine", "dishwasher", "tumble dryer", "oven", "microwave oven", "air conditioner"}
URL = re.compile(r"^https://www\.notice-facile\.com/notice/\d+/\S+$")
errs = []
rows = list(csv.DictReader(open(D / "error_codes.csv", newline="", encoding="utf-8")))
if list(rows[0].keys()) != COLS: errs.append(f"columns differ: {list(rows[0].keys())}")
seen = set()
for i, r in enumerate(rows, 2):
    for c in ("brand", "appliance_type", "code", "meaning", "source_url", "source_language", "confidence", "models"):
        if not r[c].strip(): errs.append(f"line {i}: empty {c}")
    if r["appliance_type"] not in TYPES: errs.append(f"line {i}: unknown appliance_type {r['appliance_type']!r}")
    if not URL.match(r["source_url"]): errs.append(f"line {i}: bad source_url {r['source_url']!r}")
    try:
        if not 0.85 <= float(r["confidence"]) <= 1: errs.append(f"line {i}: confidence out of [0.85, 1]")
    except ValueError: errs.append(f"line {i}: bad confidence")
    if len(r["code"]) > 8: errs.append(f"line {i}: code too long {r['code']!r}")
    for c in ("meaning", "causes", "recommended_actions"):
        if len(r[c]) > 160: errs.append(f"line {i}: {c} longer than 160 characters (facts must stay short)")
    k = (r["source_url"], re.sub(r"[\s:.\-_]", "", r["code"].lower()))
    if k in seen: errs.append(f"line {i}: duplicate (source_url, code) {k}")
    seen.add(k)
js = json.load(open(D / "error_codes.json", encoding="utf-8"))
if js != [dict(r) for r in rows]: errs.append("error_codes.json differs from error_codes.csv")
print(f"{len(rows)} rows, {len({r['source_url'] for r in rows})} source notices, {len(errs)} problems")
for e in errs[:30]: print("PROBLEM", e)
sys.exit(1 if errs else 0)
