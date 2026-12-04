"""Deterministic lexical retrieval over caller-supplied, already-ingested URL chunks."""
from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlparse


def validate_records(records: Any) -> list[str]:
    if not isinstance(records, list):
        return ["records must be a list"]
    errors: list[str] = []
    seen: set[str] = set()
    for index, row in enumerate(records):
        if not isinstance(row, dict):
            errors.append(f"record[{index}] must be an object")
            continue
        text = row.get("text")
        if not isinstance(text, str) or not text.strip():
            errors.append(f"record[{index}].text must be non-empty text")
        source_id = row.get("source_id")
        if source_id is not None:
            if not isinstance(source_id, str) or not source_id.strip():
                errors.append(f"record[{index}].source_id must be non-empty text")
            elif source_id in seen:
                errors.append(f"record[{index}].source_id is duplicated")
            else:
                seen.add(source_id)
        url = row.get("url")
        if url is not None:
            parsed = urlparse(url) if isinstance(url, str) else None
            valid_url = False
            if parsed is not None:
                try:
                    port = parsed.port
                    valid_url = (
                        parsed.scheme.casefold() in {"http", "https"}
                        and bool(parsed.hostname)
                        and parsed.username is None
                        and parsed.password is None
                        and (port is None or 1 <= port <= 65535)
                    )
                except ValueError:
                    valid_url = False
            if not valid_url:
                errors.append(f"record[{index}].url must be a valid absolute HTTP or HTTPS URL without embedded credentials")
    return errors


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]{2,}", text.casefold()))


def analyze(records: list[dict[str, Any]], question: str = "", top_k: int = 3) -> list[dict[str, Any]]:
    errors = validate_records(records)
    if errors:
        raise ValueError("; ".join(errors))
    if not isinstance(question, str):
        raise ValueError("question must be text")
    if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k < 1:
        raise ValueError("top_k must be a positive integer")

    query_terms = _tokens(question)
    if not query_terms:
        return []
    scored = []
    for index, row in enumerate(records):
        text = row["text"]
        overlap = query_terms & _tokens(text)
        score = len(overlap) / len(query_terms)
        if score > 0:
            scored.append({
                "source_id": row.get("source_id", str(index)),
                "url": row.get("url"),
                "score": round(score, 4),
                "matched_terms": sorted(overlap),
                "text": text,
            })
    return sorted(scored, key=lambda item: (-item["score"], str(item["source_id"])))[:top_k]
