from __future__ import annotations
import re
from typing import Any

def validate_records(records: list[dict[str,Any]]) -> list[str]:
    if not isinstance(records,list): return ["records must be a list"]
    return [f"record[{i}] must be an object" for i,r in enumerate(records) if not isinstance(r,dict)]
def _tokens(text: str) -> set[str]: return set(re.findall(r"[a-z0-9]{2,}",text.lower()))
def analyze(records: list[dict[str,Any]], question: str="", top_k: int=3) -> list[dict[str,Any]]:
    if top_k<1: raise ValueError("top_k must be positive")
    q=_tokens(question); scored=[]
    for i,r in enumerate(records):
        text=str(r.get("text", "")); terms=_tokens(text); overlap=q & terms
        score=len(overlap)/len(q) if q else 0.0
        scored.append({"source_id":r.get("source_id",str(i)),"url":r.get("url"),"score":round(score,4),"matched_terms":sorted(overlap),"text":text})
    return sorted(scored,key=lambda x:(-x["score"],str(x["source_id"])))[:top_k]

