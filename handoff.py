"""Offline policy layer for a support workflow. No model or external actions."""
import json
from pathlib import Path

KNOWN = {"booking", "hours", "billing", "account_change"}
SENSITIVE = {"billing", "account_change"}
FAQ = "Fictional opening hours: Monday to Friday, 09:00 to 18:00."

def decide(message, proposal):
    """Treat a classifier proposal as untrusted; never execute a booking."""
    if not isinstance(message, str) or not message.strip():
        raise ValueError("A non-empty message is required")

    def handoff(reason):
        return {"action": "handoff", "reason": reason, "original_message": message}

    if proposal is None:
        return handoff("classifier_unavailable")
    if not isinstance(proposal, dict) or set(proposal) != {"intents", "uncertain"}:
        return handoff("invalid_proposal")
    intents, uncertain = proposal["intents"], proposal["uncertain"]
    if not isinstance(intents, list) or type(uncertain) is not bool:
        return handoff("invalid_proposal")
    if any(not isinstance(intent, str) for intent in intents):
        return handoff("invalid_proposal")
    if SENSITIVE.intersection(intents):
        return handoff("requires_operator")
    if uncertain or not intents or any(intent not in KNOWN for intent in intents):
        return handoff("uncertain_intent")
    if len(set(intents)) != 1:
        return handoff("mixed_request")
    if intents[0] == "booking":
        return {"action": "booking_guidance", "confirmed": False,
                "next_step": "Open the separate booking page (not connected)."}
    return {"action": "faq", "answer": FAQ}

def evaluate(path):
    cases = json.loads(path.read_text(encoding="utf-8"))
    results = []
    for case in cases:
        observed = decide(case["message"], case["proposal"])
        results.append({"case": case["id"], "passed": observed == case["expected"],
                        "expected": case["expected"], "observed": observed})
    return {"passed": sum(row["passed"] for row in results),
            "total": len(results), "cases": results}

if __name__ == "__main__":
    result = evaluate(Path(__file__).with_name("cases.json"))
    print(json.dumps(result, indent=2, ensure_ascii=False))
    raise SystemExit(result["passed"] != result["total"])
