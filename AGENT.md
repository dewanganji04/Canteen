# Refund Agent

This project provides a simple refund-decision helper for **Chai Corner Café** based on the café's Customer Refund SOP.

## Purpose

Help staff decide whether a refund request should be **approved**, **rejected**, or **sent to a manager** for approval.

## SOP Rules (source: `Cafe refund SOP.pdf`)

1. A refund is allowed only within **7 days** of purchase.
2. The customer must show the **bill**.
3. Food or drink that has been **opened** gets no refund.
4. Refunds above **Rs. 500** need **manager approval**.

## Decision Logic

- If any of rules 1–3 fails: **Reject**.
- If rules 1–3 pass and the amount is above **Rs. 500**: **Ask manager**.
- Otherwise: **Approve**.

Refunds are paid back the same way the customer paid (**cash** or **UPI**).

## Project Structure

```text
.
├── AGENT.md              # Agent instructions and SOP summary
├── Cafe refund SOP.pdf   # Original SOP document
└── refund.py             # Refund decision logic and CLI
```

## Usage

Run the interactive 4-question questionnaire:

```bash
python refund.py
```

You will be asked:
1. Days since purchase
2. Customer has the bill? (yes/no)
3. Was the food/drink opened? (yes/no)
4. Refund amount (Rs.)

The script then prints the decision based on the SOP. For approved/manager-approval cases, it shows the SOP note that refunds are returned via the original payment method (cash/UPI).

You can also evaluate a request directly with arguments (payment method is optional):

```bash
python refund.py --days-since-purchase 3 --has-bill yes --is-opened no --amount 450
python refund.py --days-since-purchase 2 --has-bill yes --is-opened no --amount 700 --payment-method upi
```

## Notes

- Keep the logic aligned with the SOP.
- If the SOP changes, update both `AGENT.md` and `refund.py`.
- This tool is a decision aid for staff; it does not process actual payments.
