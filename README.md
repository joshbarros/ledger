# Ledger

Usage **metering and billing**: record usage, compute invoices with a free tier, and handle
Stripe-style subscription webhooks.

![license](https://img.shields.io/badge/license-MIT-blue)
![python](https://img.shields.io/badge/python-3.11%2B-blue)
![CI](https://github.com/joshbarros/ledger/actions/workflows/ci.yml/badge.svg)

## What it models

- **Usage** — `record(account, units)` accumulates metered units.
- **Invoice** — first `1000` units free, then `$0.50 / 1k` billable units.
- **Webhook** — `customer.subscription.updated` updates the account's plan (idempotent).

This is the billing core behind a usage-based AI product — the boring, auditable part that decides
what a customer owes.

## API

| Method | Path | Purpose |
|--------|------|---------|
| POST | `/usage` | `{account, units}` → running total |
| GET | `/invoice?account=` | invoice for the account |
| POST | `/webhook` | Stripe-style subscription event |

## Run

```bash
uv run uvicorn app.main:app --reload --port 8000
```

Production note: persist the maps and **verify the Stripe signature** before trusting a webhook.
