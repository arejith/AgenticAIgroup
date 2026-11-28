import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

from io import BytesIO
from pypdf import PdfReader

import time
import random
from urllib.error import HTTPError, URLError
ARXIV_REQUEST_INTERVAL = 3.0
_last_request_time = None

def _wait_for_rate_limit():

    global _last_request_time

    if _last_request_time is not None:

        elapsed = time.monotonic() - _last_request_time

        remaining = ARXIV_REQUEST_INTERVAL - elapsed

        if remaining > 0:

            print(
                f"[Rate Limit] Waiting "
                f"{remaining:.2f} seconds"
            )

            time.sleep(remaining)

    _last_request_time = time.monotonic()


def _request_with_retry(
    request,
    timeout=30,
    max_attempts=4
):

    if max_attempts < 1:
        raise ValueError("max_attempts must be positive")

    for attempt in range(max_attempts):

        _wait_for_rate_limit()

        try:

            with urllib.request.urlopen(
                request,
                timeout=timeout
            ) as response:

                return response.read()

        except (HTTPError, URLError, TimeoutError) as e:

            if isinstance(e, HTTPError):

                if e.code not in {
                    429, 500, 502, 503, 504
                }:
                    raise

            if attempt == max_attempts - 1:
                raise

            delay = 10 * (2 ** attempt)
            delay += random.uniform(0, 1)

            if isinstance(e, HTTPError):

                retry_after = e.headers.get(
                    "Retry-After"
                ) if e.headers else None

                if retry_after and retry_after.isdigit():

                    delay = max(
                        delay,
                        int(retry_after)
                    )

            print(
                f"[API Retry] "
                f"Attempt {attempt + 1}/{max_attempts} "
                f"failed: {e}"
            )

            print(
                f"[API Retry] Retrying in "
                f"{delay:.2f} seconds"
            )

            time.sleep(delay)


### helper function to clear whitespace
def _clean_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "")).strip()

def _extract_arxiv_id(raw_id_url: str) -> str:

    raw_id_url = (raw_id_url or "").strip()

    match = re.search(
        r"arxiv\.org/(?:abs|pdf)/(.+?)(?:v\d+)?$",
        raw_id_url
    )

    if match:
        return match.group(1)

    return raw_id_url.rstrip("/").split("/")[-1]


def _download_and_extract_pdf_text(
    pdf_url: str,
    max_pages: int = 12,
    max_chars: int = 25000
) -> str:

    if not pdf_url:
        return ""

    try:
        request = urllib.request.Request(
            pdf_url,
            headers={
                "User-Agent": "ITS58100-ResearchAgent/1.0"
            }
        )

        with urllib.request.urlopen(
            request,
            timeout=25
        ) as response:

            pdf_bytes = response.read()

        reader = PdfReader(BytesIO(pdf_bytes))

        extracted_chunks = []
        total_chars = 0

        for page_idx, page in enumerate(
            reader.pages[:max_pages]
        ):

            page_text = (page.extract_text() or "").strip()

            if not page_text:
                continue

            remaining = max_chars - total_chars

            if remaining <= 0:
                break

            chunk = (
                f"[Page {page_idx + 1}]\n"
                f"{page_text}"
            )

            chunk = chunk[:remaining]

            extracted_chunks.append(chunk)

            total_chars += len(chunk) + 2

        return "\n\n".join(extracted_chunks).strip()

    except Exception as exc:

        print(
            f"[Retrieval] PDF extraction failed: {exc}"
        )

        return ""


def retrieve_papers(
    query: str,
    max_results: int = 3,
    max_pages: int = 12,
    max_chars: int = 25000
) -> list[dict]:

    query = query.strip()

    if not query:
        raise ValueError("Research query cannot be empty")

    if max_results <= 0:
        raise ValueError("max_results must be positive")

    # Construct arXiv API request
    params = {
        "search_query": f"all:{query}",
        "start": 0,
        "max_results": max_results,
        "sortBy": "relevance",
        "sortOrder": "descending"
    }

    api_url = (
        "https://export.arxiv.org/api/query?"
        + urllib.parse.urlencode(params)
    )

    request = urllib.request.Request(
        api_url,
        headers={
            "User-Agent": "ITS58100-ResearchAgent/1.0"
        }
    )

    # Retrieve XML response with retry
    xml_data = _request_with_retry(
    request,
    timeout=30
        )   


    # Parse XML response
    root = ET.fromstring(xml_data)

    namespace = {
        "atom": "http://www.w3.org/2005/Atom"
    }

    papers = []
    seen_ids = set()

    for entry in root.findall("atom:entry", namespace):

        raw_id = entry.findtext(
            "atom:id", "", namespace
        )

        paper_id = _extract_arxiv_id(raw_id)

        # Prevent duplicate papers
        if not paper_id or paper_id in seen_ids:
            continue

        seen_ids.add(paper_id)

        title = _clean_whitespace(
            entry.findtext("atom:title", "", namespace)
        )

        abstract = _clean_whitespace(
            entry.findtext("atom:summary", "", namespace)
        )

        published = entry.findtext(
            "atom:published", "", namespace
        )

        authors = [
            _clean_whitespace(
                author.findtext("atom:name", "", namespace)
            )
            for author in entry.findall(
                "atom:author", namespace
            )
        ]

        # Find PDF download URL
        pdf_url = ""

        for link in entry.findall("atom:link", namespace):

            if link.attrib.get("title") == "pdf":
                pdf_url = link.attrib.get("href", "")
                break

        if pdf_url.startswith("http://arxiv.org/"):
            pdf_url = pdf_url.replace(
                "http://", "https://", 1
            )

        # Download and extract PDF content
        pdf_text = _download_and_extract_pdf_text(
            pdf_url,
            max_pages=max_pages,
            max_chars=max_chars
        )

        # Fallback to abstract if extraction fails
        if pdf_text:
            paper_text = pdf_text
            evidence_source = "pdf_extract"
        else:
            paper_text = abstract
            evidence_source = "abstract_only"

        papers.append({
            "paper_id": paper_id,
            "title": title,
            "authors": authors,
            "published": published,
            "abstract": abstract,
            "source_url": raw_id,
            "pdf_url": pdf_url,
            "paper_text": paper_text,
            "evidence_source": evidence_source
        })

    return papers
