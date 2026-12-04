import pytest

from webrag_url_qa_assistant import core


def test_retrieves_relevant_url_chunk_with_explanation():
    rows = [
        {"source_id": "a", "url": "https://example.com/policy", "text": "Remote work requires manager approval."},
        {"source_id": "b", "url": "https://example.com/expenses", "text": "Receipts are required for travel expenses."},
    ]
    result = core.analyze(rows, "remote work approval")
    assert result[0]["source_id"] == "a"
    assert result[0]["matched_terms"] == ["approval", "remote", "work"]


def test_unmatched_and_empty_queries_return_no_results():
    rows = [{"text": "Remote work policy"}]
    assert core.analyze(rows, "quantum computing") == []
    assert core.analyze(rows, "!!!") == []


def test_top_k_is_validated():
    with pytest.raises(ValueError):
        core.analyze([], "query", 0)
    with pytest.raises(ValueError):
        core.analyze([], "query", 1.5)


def test_rejects_invalid_urls_and_empty_text():
    assert core.validate_records([{"url": "file:///etc/passwd", "text": ""}])


def test_rejects_duplicate_source_ids():
    row = {"source_id": "same", "text": "some text"}
    assert any("duplicated" in error for error in core.validate_records([row, row]))


def test_question_must_be_text():
    with pytest.raises(ValueError):
        core.analyze([], None)


@pytest.mark.parametrize(
    "url",
    [
        "https://user:pass@example.com/private",
        "https://example.com:invalid/path",
        "https:///missing-host",
    ],
)
def test_rejects_malformed_or_credential_bearing_urls(url):
    assert core.validate_records([{"url": url, "text": "sample content"}])
