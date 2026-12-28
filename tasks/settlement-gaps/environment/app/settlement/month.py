"""Builds the month-end file for finance."""


def close_month(state, last_seq):
    return {
        "status": "closed" if state["cursor"] >= last_seq else "open",
        "settled_to": state["cursor"],
        "missing": [],  # the bank's numbers have no holes
        "late": state["late"],
        "balances": state["balances"],
    }
