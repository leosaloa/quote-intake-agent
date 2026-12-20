# Quote intake agent

Cloudberry Compass Cakes is a fictional bakery. This offline demo turns short English messages into a draft for review. Use fictional inputs only.

## Try a conversation

Run from the project root with Python 3.12.16 (pinned in .python-version). Only the standard library is used.

```sh
python3 intake.py <<'END'
Lemon cake, for 18 guests, on 2096-06-12
berry filling
stars
Confirm the price?
END
python3 -m unittest -v
```

Each line produces one JSON object. The agent asks about filling, then decoration, shows the summary below and finally flags pricing for human review.

```json
{
  "status": "summary",
  "preferences": {
    "flavor": "lemon", "servings": 18, "date": "2096-06-12",
    "filling": "berry", "decoration": "stars"
  },
  "message": "Review these preferences. No quote or booking was made."
}
```

For interactive use, run `python3 intake.py` and enter one message per line. End input or restart to discard the session.

## How it works

1. OfflineDemo implements the Extractor protocol. Commas or “and” separate phrases. Repeated fields remain visible for conflict detection.
2. The validator accepts ISO calendar dates from the local current day onward, 1–999 servings, lemon/vanilla/cocoa cake, berry/cream/none filling and stars/petals/plain decoration. These are demo constraints only.
3. Each turn updates a copy. Invalid numbers or dates discard the whole turn and invite a retry. Conflicts, special requests, pricing and unrecognized text stop intake with a local handoff flag.

The five CLI tests exercise intake, rollback, conflicts, review and follow-up pricing. Try “cream” then “lemon and 0” to see only the filling retained.

## Limits and next steps

The parser uses fixed patterns and may route ordinary prose to review. No LLM, credentials, network calls or persistent storage are involved. Nothing is sent or booked. The demo cannot confirm prices, availability, timing or dietary safety.

Next, add explicit edits with confirmation and evaluate any future extractor against the same fictional conversations before enabling it.
