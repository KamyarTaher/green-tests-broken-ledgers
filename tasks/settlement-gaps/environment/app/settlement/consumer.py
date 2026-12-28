"""Settles the bank's transfers page by page."""

from copy import deepcopy


def apply_page(state, page):
    """Take in one page and return the new state."""
    state = deepcopy(state)
    for transfer in sorted(page, key=lambda transfer: transfer["seq"]):
        if transfer["seq"] <= state["cursor"]:
            continue  # a repeat
        settle(state, transfer)
        state["cursor"] = transfer["seq"]
    return state


def settle(state, transfer):
    """Move the money, or note that the paying account has too little."""
    balances = state["balances"]
    if balances[transfer["from"]] < transfer["cents"]:
        state["rejected"].append(transfer["seq"])
    else:
        balances[transfer["from"]] -= transfer["cents"]
        balances[transfer["to"]] += transfer["cents"]
