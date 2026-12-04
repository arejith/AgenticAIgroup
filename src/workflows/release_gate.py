import re

from urllib.parse import urlsplit

from src.workflows.evaluation import valid_evidence,non_empty_text

from src.workflows.states import ResearchState
from src.observability import add_trace_metadata,trace_failure


URL_PATTERN = re.compile(
    r"https?://[^\s<>\[\]()\"`*]+",
    flags=re.IGNORECASE
)

REFERENCES_PATTERN = re.compile(
    r"^[ \t]*#{1,6}[ \t]+(?:\d+\.[ \t]*)?References[ \t]*$",
    flags=re.IGNORECASE | re.MULTILINE
)


def normalize_url(url):

    if not non_empty_text(url):
        return None

    try:

        parsed = urlsplit(
            url.strip().rstrip(".,;")
        )

        if parsed.scheme.lower() not in {"http", "https"}:
            return None

        if not parsed.hostname:
            return None

        if parsed.username or parsed.password:
            return None

        return (
            parsed.netloc.lower(),
            parsed.path.rstrip("/"),
            parsed.query,
            parsed.fragment
        )

    except ValueError:

        return None

def symbolic_rules(report, evidence):

    evidence_present = bool(evidence)

    evidence_valid = (
        evidence_present
        and all(
            valid_evidence(paper)
            and normalize_url(paper["source_url"]) is not None
            for paper in evidence
        )
    )

    allowed_sources = set()

    if evidence_valid:

        allowed_sources = {
            normalize_url(paper["source_url"])
            for paper in evidence
        }

    references_match = REFERENCES_PATTERN.search(report)

    references_present = references_match is not None

    reference_urls = []

    if references_present:

        references_text = report[references_match.end():]

        reference_urls = [
            normalize_url(url)
            for url in URL_PATTERN.findall(references_text)
        ]

    report_urls = [
        normalize_url(url)
        for url in URL_PATTERN.findall(report)
    ]

    source_cited = any(
        url in allowed_sources
        for url in reference_urls
    )

    citation_sources_valid = (
        bool(reference_urls)
        and all(
            url is not None and url in allowed_sources
            for url in report_urls
        )
    )

    return {
        "evidence_present": evidence_present,
        "evidence_valid": evidence_valid,
        "references_present": references_present,
        "source_cited": source_cited,
        "citation_sources_valid": citation_sources_valid
    }

def release_gate(report, evidence):

    if (
        not isinstance(report, str)
        or not isinstance(evidence, list)
    ):

        return (
            "BLOCKED",
            {"well_formed": False},
            ["well_formed"]
        )

    checks = symbolic_rules(report, evidence)

    failed = [
        name
        for name, passed in checks.items()
        if not passed
    ]

    decision = "BLOCKED" if failed else "APPROVED"

    return decision, checks, failed

def symbolic_release_gate_node(state: ResearchState):

    decision, checks, failed = release_gate(
        state.get("draft_outline"),
        state.get("citation_sources")
    )

    add_trace_metadata({
        "evaluation_stage": "symbolic_release_gate",
        "release_decision": decision,
        "release_gate_checks": checks,
        "failed_rules": failed,
        "checks_passed": sum(
            value is True for value in checks.values()
        ),
        "checks_failed": len(failed)
    })

    print("[SYMBOLIC RELEASE GATE]")

    for name, passed in checks.items():
        print(f"{name}: {passed}")

    print("[RELEASE DECISION]", decision)

    result = {
        "release_gate_decision": decision,
        "release_gate_checks": checks,
        "release_gate_failed_rules": failed,
        "release_eligible": False
    }

    if decision != "APPROVED":

        trace_failure("SymbolicReleaseBlocked")

        return {
            **result,
            "workflow_status": "failed",
            "error": "Symbolic release gate blocked output"
        }

    add_trace_metadata({
        "execution_status": "success"
    })

    return {
        **result,
        "error": None
    }