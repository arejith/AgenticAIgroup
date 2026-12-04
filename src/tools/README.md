# Academic paper retrieval

`paper_retrieval.py` implements the arXiv backend used by the MCP server.

| Function | Responsibility |
|---|---|
| `_wait_for_rate_limit` | Enforce a three-second interval between retried API requests in the process. |
| `_request_with_retry` | Up to four attempts; retry HTTP 429/500/502/503/504, URL errors and timeouts with exponential backoff, jitter and numeric Retry-After support. |
| `_clean_whitespace` / `_extract_arxiv_id` | Normalize text and derive paper identifiers. |
| `_download_and_extract_pdf_text` | Download PDF and extract bounded text using pypdf. |
| `retrieve_papers` | Query arXiv Atom API, parse metadata and attach extracted evidence. |

`retrieve_papers(query, max_results=3, max_pages=12, max_chars=25000)` returns paper dictionaries with identifiers, title, authors, publication date, abstract, URLs, paper text and `evidence_source`. PDF extraction falls back to abstract-only evidence when unavailable. The research workflow requests one result per query via MCP.

The retry helper applies to API retrieval; PDF download has a separate timeout and fallback. This is not a full-text systematic review, OCR pipeline or peer-review verification service. Network access is required. Retry logs may include raw exception text.
