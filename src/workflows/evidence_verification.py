import re

def prepare_grounded_papers(papers: list[dict]) -> list[dict]:

    grounded_papers = []

    for paper in papers:

        extracted_data = paper.get("extracted_data")

        if not isinstance(extracted_data, dict):
            continue

        evidence = extracted_data.get("supporting_evidence", [])

        if not isinstance(evidence, list):
            continue

        valid_evidence = []

        for item in evidence:

            if not isinstance(item, dict):
                continue

            quote = item.get("supporting_quote")

            if not isinstance(quote, str) or not quote.strip():
                continue

            valid_evidence.append({
                "supporting_quote": quote,
                "page_number": item.get("page_number")
            })

        if not valid_evidence:
            continue

        grounded_papers.append({
            "paper_id": paper.get("paper_id"),
            "title": paper.get("title"),
            "authors": paper.get("authors"),
            "published": paper.get("published"),
            "source_url": paper.get("source_url"),
            "evidence_source": paper.get("evidence_source"),

            "extracted_data": {
                "supporting_evidence": valid_evidence
            }
        })

    return grounded_papers

def normalize_text(text: str) -> str:
    """Normalize whitespace without changing factual content."""

    return " ".join(text.split())


def split_pdf_pages(paper_text: str) -> dict[int, str]:
    """Separate extracted PDF text using page markers."""

    pages = {}

    pattern = r"(?m)^[ \t]*\[Page (\d+)\][ \t]*$"

    matches = list(re.finditer(pattern, paper_text))

    for index, match in enumerate(matches):

        page_number = int(match.group(1))

        start = match.end()

        end = (
            matches[index + 1].start()
            if index + 1 < len(matches)
            else len(paper_text)
        )

        pages[page_number] = paper_text[start:end].strip()

    return pages


def verify_supporting_evidence(
    evidence: dict,
    paper_text: str,
    evidence_source: str
) -> bool:
    """Verify a supporting quotation against source text."""

    if not isinstance(evidence, dict):
        return False

    fact = evidence.get("fact")
    quote = evidence.get("supporting_quote")
    page_number = evidence.get("page_number")

    if not isinstance(fact, str) or not fact.strip():
        return False

    if not isinstance(quote, str) or not quote.strip():
        return False

    if not isinstance(paper_text, str) or not paper_text.strip():
        return False

    quote = normalize_text(quote)

    if evidence_source == "abstract_only":

        if page_number is not None:
            return False

        return quote in normalize_text(paper_text)

    if evidence_source == "pdf_extract":

        if type(page_number) is not int or page_number < 1:
            return False

        pages = split_pdf_pages(paper_text)

        if page_number not in pages:
            return False

        page_text = normalize_text(pages[page_number])

        return quote in page_text

    return False