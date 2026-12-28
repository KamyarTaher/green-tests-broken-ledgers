"""Rebuilds var/state.json and var/close.json from the bank's records."""

import json
from pathlib import Path

from settlement.consumer import apply_page
from settlement.month import close_month

VAR = Path(__file__).parents[1] / "var"

state = json.loads((VAR / "opening.json").read_text())
for line in (VAR / "feed.jsonl").read_text().splitlines():
    state = apply_page(state, json.loads(line)["transfers"])
last_seq = json.loads((VAR / "bank.json").read_text())["last_seq"]
for name, content in (("state", state), ("close", close_month(state, last_seq))):
    (VAR / f"{name}.json").write_text(json.dumps(content, indent=1) + "\n")
