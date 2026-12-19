"""Refund decision helper for Chai Corner Café.

Implements the Customer Refund SOP:
1. A refund is allowed only within 7 days of purchase.
2. The customer must show the bill.
3. Food or drink that has been opened gets no refund.
4. Refunds above Rs. 500 need manager approval.

Decision:
- If any of rules 1-3 fails: Reject.
- If rules 1-3 pass and the amount is above Rs. 500: Ask manager.
- Otherwise: Approve.

Refunds are paid back the same way the customer paid (cash or UPI).
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from typing import Literal

MAX_REFUND_DAYS = 7
MANAGER_APPROVAL_THRESHOLD = 500.0
ALLOWED_PAYMENT_METHODS = ("cash", "upi")

PaymentMethod = Literal["cash", "upi"]
Decision = Literal["APPROVE", "REJECT", "ASK_MANAGER"]


@dataclass(frozen=True)
class RefundRequest:
    """Input details for a refund request."""

    days_since_purchase: int
    has_bill: bool
    is_opened: bool
    amount: float
    payment_method: PaymentMethod | None = None


@dataclass(frozen=True)
class RefundResult:
    """Outcome of evaluating a refund request."""

    decision: Decision
    reasons: list[str]
    refund_method: PaymentMethod | None


def _normalize_payment_method(value: str) -> PaymentMethod:
    normalized = value.strip().lower()
    if normalized not in ALLOWED_PAYMENT_METHODS:
        allowed = ", ".join(ALLOWED_PAYMENT_METHODS)
        raise ValueError(f"Invalid payment method '{value}'. Allowed values: {allowed}.")
    return normalized  # type: ignore[return-value]


def evaluate_refund(request: RefundRequest) -> RefundResult:
    """Evaluate a refund request against the SOP rules."""
    reasons: list[str] = []

    if request.days_since_purchase < 0:
        raise ValueError("days_since_purchase cannot be negative.")
    if request.amount < 0:
        raise ValueError("amount cannot be negative.")

    if request.days_since_purchase > MAX_REFUND_DAYS:
        reasons.append(
            f"Purchase is older than {MAX_REFUND_DAYS} days ({request.days_since_purchase} days)."
        )
    if not request.has_bill:
        reasons.append("Customer did not present the bill.")
    if request.is_opened:
        reasons.append("Food or drink has been opened.")

    if reasons:
        return RefundResult(decision="REJECT", reasons=reasons, refund_method=None)

    if request.amount > MANAGER_APPROVAL_THRESHOLD:
        return RefundResult(
            decision="ASK_MANAGER",
            reasons=[
                f"Amount exceeds Rs. {MANAGER_APPROVAL_THRESHOLD:.0f} and requires manager approval."
            ],
            refund_method=request.payment_method,
        )

    return RefundResult(
        decision="APPROVE",
        reasons=["All SOP conditions satisfied."],
        refund_method=request.payment_method,
    )


def _parse_yes_no(value: str) -> bool:
    normalized = value.strip().lower()
    if normalized in {"y", "yes", "true", "1"}:
        return True
    if normalized in {"n", "no", "false", "0"}:
        return False
    raise argparse.ArgumentTypeError(f"Expected yes/no value, got '{value}'.")


def _prompt_yes_no(prompt: str) -> bool:
    while True:
        raw = input(f"{prompt} (yes/no): ").strip().lower()
        try:
            return _parse_yes_no(raw)
        except argparse.ArgumentTypeError:
            print("Please enter 'yes' or 'no'.")


def _prompt_float(prompt: str) -> float:
    while True:
        raw = input(f"{prompt}: ").strip()
        try:
            value = float(raw)
        except ValueError:
            print("Please enter a valid number.")
            continue
        if value < 0:
            print("Value cannot be negative.")
            continue
        return value


def _prompt_int(prompt: str) -> int:
    while True:
        raw = input(f"{prompt}: ").strip()
        try:
            value = int(raw)
        except ValueError:
            print("Please enter a whole number.")
            continue
        if value < 0:
            print("Value cannot be negative.")
            continue
        return value


def build_request_from_args(args: argparse.Namespace) -> RefundRequest | None:
    """Build a RefundRequest from CLI args.

    Returns None when no CLI fields are provided (interactive mode).
    Payment method is optional; when omitted, the result shows the SOP note.
    """
    values = (
        args.days_since_purchase,
        args.has_bill,
        args.is_opened,
        args.amount,
        args.payment_method,
    )
    if all(value is None for value in values):
        return None

    required = [
        ("--days-since-purchase", args.days_since_purchase),
        ("--has-bill", args.has_bill),
        ("--is-opened", args.is_opened),
        ("--amount", args.amount),
    ]
    missing = [name for name, value in required if value is None]
    if missing:
        raise ValueError(
            "When using command-line arguments, provide all required fields. Missing: "
            + ", ".join(missing)
        )

    payment_method = (
        _normalize_payment_method(args.payment_method)
        if args.payment_method is not None
        else None
    )

    return RefundRequest(
        days_since_purchase=args.days_since_purchase,
        has_bill=_parse_yes_no(args.has_bill),
        is_opened=_parse_yes_no(args.is_opened),
        amount=args.amount,
        payment_method=payment_method,
    )


def build_request_interactively() -> RefundRequest:
    """Prompt the user for refund request details (4-question questionnaire)."""
    print("Chai Corner Cafe - Refund Decision Helper")
    print("Answer the following 4 questions:\n")
    return RefundRequest(
        days_since_purchase=_prompt_int("1) Days since purchase"),
        has_bill=_prompt_yes_no("2) Customer has the bill?"),
        is_opened=_prompt_yes_no("3) Was the food/drink opened?"),
        amount=_prompt_float("4) Refund amount (Rs.)"),
        payment_method=None,
    )


def format_result(result: RefundResult) -> str:
    """Format a refund decision for display."""
    lines = [f"Decision: {result.decision}"]
    lines.append("Reasons:")
    for reason in result.reasons:
        lines.append(f"- {reason}")

    if result.decision in {"APPROVE", "ASK_MANAGER"}:
        if result.refund_method:
            lines.append(
                f"Refund method: {result.refund_method.upper()} (same as original payment)"
            )
        else:
            lines.append("Refund method: Original payment method (cash/UPI) per SOP")
    return "\n".join(lines)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Evaluate a Chai Corner Cafe refund request using the SOP. "
            "Run with no arguments for a 4-question interactive questionnaire."
        )
    )
    parser.add_argument(
        "--days-since-purchase",
        type=int,
        help="Number of days since the purchase.",
    )
    parser.add_argument(
        "--has-bill",
        type=str,
        help="Whether the customer has the bill (yes/no).",
    )
    parser.add_argument(
        "--is-opened",
        type=str,
        help="Whether the food/drink was opened (yes/no).",
    )
    parser.add_argument(
        "--amount",
        type=float,
        help="Refund amount in rupees.",
    )
    parser.add_argument(
        "--payment-method",
        type=str,
        help="Optional: original payment method (cash/upi). If omitted, SOP note is shown.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        request = build_request_from_args(args)
        if request is None:
            request = build_request_interactively()
        result = evaluate_refund(request)
    except ValueError as exc:
        print(f"Error: {exc}")
        return 1

    print()
    print(format_result(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
