"""Cloudberry Compass Cakes | offline demo."""
import json
import re
import sys
from datetime import date
from typing import Protocol

QUESTIONS = {
    "date": "What is the event date (YYYY-MM-DD)?",
    "servings": "How many servings?",
    "flavor": "Which cake flavor (lemon, vanilla or cocoa)?",
    "filling": "Which filling (berry, cream or none)?",
    "decoration": "Which decoration (stars, petals or plain)?",
}
OPTIONS = {
    "flavor": {"lemon", "vanilla", "cocoa"},
    "filling": {"berry", "cream", "none"},
    "decoration": {"stars", "petals", "plain"},
}


class Review(Exception):
    """Stop automatic intake and return a local review flag."""


class Extractor(Protocol):
    def extract(self, message: str) -> list[tuple[str, str]]: ...


class OfflineDemo:
    def extract(self, message):
        line = message.strip().lower().removesuffix(".")
        if re.search(r"\b(price|pricing|cost|quote|how much)\b|[$£€]", line):
            raise Review("pricing")
        if re.search(r"allerg|free\b|vegan|custom|special|tier", line):
            raise Review("special request")

        pairs = []
        for part in re.split(r",|\band\b", line):
            part = part.strip()
            if match := re.fullmatch(r"(?:on |date )?([0-9]+-[0-9]+-[0-9]+)", part):
                pairs.append(("date", match[1]))
            elif match := re.fullmatch(r"(?:for )?(-?[0-9]+)(?: guests?| servings?)?", part):
                pairs.append(("servings", match[1]))
            else:
                for field, choices in OPTIONS.items():
                    suffix = " cake" if field == "flavor" else " " + field
                    value = part.removesuffix(suffix)
                    if value in choices:
                        pairs.append((field, value))
                        break
                else:
                    raise Review("unsupported message")
        return pairs


def validate(field, value, today):
    if field == "date":
        parsed = date.fromisoformat(value)
        if parsed.isoformat() != value or parsed < today:
            raise ValueError
        return value
    if field == "servings":
        if not re.fullmatch(r"[0-9]{1,3}", value) or int(value) < 1:
            raise ValueError
        return int(value)
    if value not in OPTIONS.get(field, set()):
        raise Review("unsupported preference")
    return value


def turn(state, message, extractor: Extractor, today):
    draft = state.copy()
    try:
        for field, raw in extractor.extract(message):
            value = validate(field, raw, today)
            if field in draft and draft[field] != value:
                raise Review(f"conflicting {field}")
            draft[field] = value
    except Review as reason:
        return dict(status="handoff", preferences=state, reason=str(reason),
                    message="Human review needed. Nothing was sent.")
    except ValueError:
        return dict(status="invalid", preferences=state,
                    message=f"Retry the entire message. {QUESTIONS[field]}")

    for field, question in QUESTIONS.items():
        if field not in draft:
            return dict(status="ask", preferences=draft, message=question)
    return dict(status="summary", preferences=draft,
                message="Review these preferences. No quote or booking was made.")


def main():
    state = {}
    extractor = OfflineDemo()
    for line in sys.stdin:
        result = turn(state, line, extractor, date.today())
        print(json.dumps(result), flush=True)
        if result["status"] == "handoff":
            break
        state = result["preferences"]


if __name__ == "__main__":
    main()
