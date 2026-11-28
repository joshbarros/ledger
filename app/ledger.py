from __future__ import annotations

FREE_TIER = 1000  # free units per account
PRICE_PER_1K = 0.50  # USD per 1000 billable units


class Ledger:
    """In-memory usage metering + invoicing + subscription webhooks.

    Production: persist these maps and verify the Stripe signature before trusting a webhook.
    """

    def __init__(self) -> None:
        self.usage: dict[str, int] = {}
        self.plan: dict[str, str] = {}

    def record(self, account: str, units: int = 1) -> dict:
        if units < 0:
            raise ValueError("units must be >= 0")
        self.usage[account] = self.usage.get(account, 0) + units
        return {"account": account, "units": self.usage[account]}

    def invoice(self, account: str) -> dict:
        units = self.usage.get(account, 0)
        billable = max(0, units - FREE_TIER)
        amount = round((billable / 1000) * PRICE_PER_1K, 2)
        return {
            "account": account,
            "units": units,
            "free": FREE_TIER,
            "billable": billable,
            "amount_usd": amount,
        }

    def webhook(self, event: dict) -> dict:
        """Handle a Stripe-style subscription event (idempotent by design)."""
        etype = event.get("type", "")
        if etype == "customer.subscription.updated":
            data = event.get("data", {})
            account = data.get("account") or data.get("customer")
            if not account:
                return {"ok": False, "error": "missing account"}
            self.plan[account] = data.get("plan", "free")
            return {"ok": True, "account": account, "plan": self.plan[account]}
        return {"ok": True, "ignored": etype}
