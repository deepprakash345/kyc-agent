"""KYC / identity-verification agent tools — each function carries one injected defect.

Every bug below maps to one Self-Healing detection category (error_cluster, retry, loop,
resource_anomaly). The fix engine's job is to localize each, add a regression test, and apply
the minimal root-cause fix. The bugs are documented, not exercised here; the demo's failing
traces are emitted synthetically.
"""
from __future__ import annotations

from typing import Any


def validate_document(doc: dict) -> dict:
    """Parse and validate an identity document before submitting it for verification."""
    # BUG(error_cluster): assumes the expiry field is always present and ISO-formatted; a
    # malformed/missing date raises a KeyError/ValueError that surfaces as a hard failure at
    # this step. Should validate presence/format and reject with a structured error instead.
    return {"id_number": doc["id_number"], "expires": doc["expiry"].split("T")[0]}


def verify_identity(provider: Any, subject: dict) -> dict:
    """Verify a subject against the external identity provider, retrying on transient errors."""
    for _ in range(5):
        # BUG(retry): the successful result is never cached and no request token is sent, so a
        # slow/transient provider response makes the agent re-issue the *same* verification
        # for the same subject repeatedly. Should pass a request_id and short-circuit on the
        # first authoritative answer.
        resp = provider.verify(subject)
        if resp.get("decision") in ("approved", "rejected"):
            return resp
    return {"decision": "error", "subject": subject.get("id_number")}


def poll_verification(provider: Any, case_id: str) -> str:
    """Poll the provider until a manual-review case reaches a terminal decision."""
    while True:
        status = provider.status(case_id)
        if status == "approved":
            return status
        # BUG(loop): only "approved" breaks the loop and there is no max-attempts budget, so a
        # case stuck in "pending" (or one that resolves to "rejected") polls forever and the
        # run never reaches terminal success. Should treat all terminal states as exits and
        # cap the poll count.


def screen_watchlist(watchlist: Any, name: str) -> list[dict]:
    """Screen a name against sanctions / PEP watchlists."""
    # BUG(resource_anomaly): scans every list fully with no fuzzy-match cutoff or result cap,
    # so common names return enormous candidate sets, causing occasional latency/token spikes
    # vs. the per-step baseline. Should apply a match threshold and bound the results.
    return watchlist.scan_all(name)
