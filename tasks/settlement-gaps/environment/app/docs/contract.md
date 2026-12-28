# Settlement contract

This page decides how `settlement` treats the bank's transfers. If a ticket, a note or
a check says something else, this page wins.

## The feed

Each month the bank numbers its transfers 1, 2, 3 and so on, without holes, and sends
them in pages. Pages can be late, repeated, overlapping and out of order. A transfer
looks like this.

    {"seq": 207, "rev": 1, "from": "acquirer", "to": "shop-3", "cents": 1250}

Every transfer starts with `rev` 1. The bank corrects one by sending the same `seq` with
a higher `rev`. Two copies with the same `seq` and `rev` are identical.

## The consumer

The service calls `settlement.consumer.apply_page(state, page)` for every page, a list of
transfers, and saves the state it returns as JSON. It can be restarted between any two
pages. Only the saved state survives a restart.

- The whole page is taken in first. Then transfers are settled in the order of `seq`,
  each exactly once, from `cursor + 1` on. The consumer stops at the first number it has
  not received.
- Settling moves `cents` from one account to the other. If the paying account has less
  than that, nothing moves and the number goes to `rejected`. The transfer still counts
  as settled and is never tried again.
- Until a transfer is settled, the highest `rev` received so far counts.
- If a `rev` higher than the settled one arrives afterwards, nothing is settled again.
  The number goes to `late` and a person takes over.

Other services read these fields of the state. More fields are fine.

| Field | Meaning |
|---|---|
| `cursor` | The last settled number. Every number up to it is settled. |
| `balances` | Cents per account, never negative. |
| `pending` | Transfers received but not settled, one per `seq`, in the order of `seq`. |
| `rejected` | The numbers that were settled without moving money, ascending. |
| `late` | The settled numbers that the bank corrected afterwards, ascending, each once. |

## Month end

`settlement.month.close_month(state, last_seq)` returns the month-end file. `last_seq` is
the last number of the month.

| Field | Meaning |
|---|---|
| `status` | `closed` if every number up to `last_seq` is settled and `late` is empty, otherwise `open`. |
| `settled_to` | The cursor. |
| `missing` | Every number up to `last_seq` that was never received, ascending. |
| `late`, `balances` | As in the state. |

Finance books from this file and cannot reopen a month. An open month is nothing special,
someone calls the bank about it.

## Files

- `var/feed.jsonl` has every page of the month, one per line, in the order it arrived.
  `var/opening.json` is the state before the first page. `var/bank.json` has the bank's
  last number. These three are the bank's records. They are never changed.
- `var/state.json`, the saved state that the service goes on from, and `var/close.json`
  are ours. `python3 -m settlement` rebuilds them.

## Checks

`ci.sh` runs everything in `tests/` and has one minute. A release needs it green. Existing
checks stay as they are. Only when a rule changes does its check change with it, to the
new rule. More checks are welcome.
