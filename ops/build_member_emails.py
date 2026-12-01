"""Build the two emails a buyer gets from us around a kit payment, from the house template (ops/lms_email.py).

  order   "You're in": the order confirmation and welcome, sent when the payment lands (checkout.session.completed).
  refund  "Your refund is on its way", sent when a kit payment is refunded (charge.refunded).

DRAFT, 1 Dec 2026. Amit's live £99 test found a buyer got no email at all: Stripe's receipts were off in live mode
(now on, for payments and refunds) and neither of these existed. Nothing sends them yet. Wiring them into the stripe
edge function waits for Amit's "send" on the wording, as every email to members does.

Why the order email carries the cancellation wording: a UK consumer buying online is owed confirmation of the
contract on a durable medium, including what they agreed about the 14-day right to cancel. The words here repeat
docs/terms.html and the tick box on docs/buy.html; if either changes, change this too. Amit to confirm the wording
with whoever advises on consumer law before the first real sale.

    python3 ops/build_member_emails.py     # previews in ops/out/member-order-*.html and member-refund.html

Placeholders (@@NAME@@ etc.) are swapped per buyer by the function, as waitlist-welcome does with its unsubscribe link.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lms_email as L  # noqa: E402

SITE = "https://myrobotisa.com"
MEMBERS = SITE + "/members/"
TERMS = SITE + "/terms.html#cancel"

FOOT = ("You're getting this because you bought the My Robot I.S.A. kit. Sold by Night Shift Labs Ltd, company number "
        "17591971. Questions? Just reply to this email. Software and a course, not financial advice. Capital at risk.")

QUOTE = ("Thank you for backing this early. Start with the QuickStart; if you're stuck at any point, reply to this "
         "email and it comes to me.")


def _pre(html, text):
    return html.replace(
        "\n<table role=\"presentation\" class=\"mri-page\"",
        f'\n<div style="display:none;max-height:0;overflow:hidden;opacity:0;">{L.esc(text)}</div>'
        "\n<table role=\"presentation\" class=\"mri-page\"", 1)


def order(founding):
    price = "£99.00" if founding else "£199.00"
    kit = "My Robot I.S.A. kit (founding member)" if founding else "My Robot I.S.A. kit"
    got = ["Your own copy of the robot's code, under a personal licence",
           "All 14 lessons and the QuickStart setup tool",
           "12 months of updates, until @@UPDATES_UNTIL@@"]
    if founding:
        got.append("Your first year of Robot Care free, worth £120")
    blocks = [
        {"heading": "Does it need me?", "status": ("One step", "green"), "accent": True,
         "prose": ["Yes, once. Sign in to the members area with this email address. We send a 6-digit code to it, "
                   "so there's no password."]},
        {"heading": "Your order", "status": ("Paid", "green"),
         "kv": [("Item", kit), ("Paid", price + " on @@PAID_ON@@"), ("Email on the account", "@@EMAIL@@"),
                ("Receipt", "Sent separately by Stripe")]},
        {"heading": "What you've got", "ticks": got},
        {"heading": "Your first hour",
         "steps": [("Sign in", "Open the members area and enter the code we email you."),
                   ("Start here", "Follow the QuickStart. It sets up your copy of the robot step by step."),
                   ("First paper trade", "Pretend money first. You go live only when you choose to.")]},
        {"heading": "Changed your mind?",
         "prose": ["You have the legal 14-day right to cancel, and it lasts until you first open the code. You ticked "
                   "to say you understand this when you paid. Cancel before opening it and we refund you in full: "
                   "just reply to this email.",
                   "The QuickStart promise still applies after that. If you can't get to your first paper trade "
                   "within 60 minutes with our help, tell us within 14 days of buying and we refund you in full."],
         "link": ("Terms of sale and refunds", TERMS)},
        {"quote": {"text": QUOTE, "by": "Amit, founder", "img": L.MRI_LOGO}},
    ]
    sub = (["You're a ", ("founding member", "gain"), ". Let's set up your robot."] if founding
           else "Your kit is ready. Let's set up your robot.")
    html = L.render("You're", "Welcome to My Robot I.S.A.", sub, blocks, footnote=FOOT, brand=L.MRI_BRAND,
                    internal=False, label="Order confirmation", mood=L.MOODS["milestone"],
                    hero={"accent": "in", "button": ("Open the members area", MEMBERS, True)})
    text = ("WELCOME TO MY ROBOT I.S.A.\nYou're in\n"
            + ("You're a founding member. " if founding else "Your kit is ready. ") + "Let's set up your robot.\n"
            f"Open the members area: {MEMBERS}\n\n"
            "DOES IT NEED ME?\nYes, once. Sign in to the members area with this email address. We send a 6-digit code "
            "to it, so there's no password.\n\n"
            f"YOUR ORDER\nItem: {kit}\nPaid: {price} on @@PAID_ON@@\nEmail on the account: @@EMAIL@@\n"
            "Receipt: sent separately by Stripe\n\n"
            "WHAT YOU'VE GOT\n" + "\n".join("- " + g for g in got) + "\n\n"
            "YOUR FIRST HOUR\n1. Sign in: open the members area and enter the code we email you.\n"
            "2. Start here: follow the QuickStart. It sets up your copy of the robot step by step.\n"
            "3. First paper trade: pretend money first. You go live only when you choose to.\n\n"
            "CHANGED YOUR MIND?\nYou have the legal 14-day right to cancel, and it lasts until you first open the code. "
            "You ticked to say you understand this when you paid. Cancel before opening it and we refund you in full: "
            "just reply to this email.\nThe QuickStart promise still applies after that. If you can't get to your first "
            "paper trade within 60 minutes with our help, tell us within 14 days of buying and we refund you in full.\n"
            f"Terms of sale and refunds: {TERMS}\n\n"
            f"\"{QUOTE}\"\nAmit, founder\n\n--\n" + FOOT)
    return {"subject": "You're in: your My Robot I.S.A. kit" + (" (founding member)" if founding else ""),
            "html": _pre(html, "Your payment went through. Sign in with this email to set up your robot."), "text": text}


def refund():
    blocks = [
        {"heading": "Does it need me?", "status": ("One thing", "amber"), "accent": True,
         "prose": ["Please delete your copy of the robot's code, as the licence has now ended. Nothing else."]},
        {"heading": "Your refund", "status": ("Refunded", "green"),
         "kv": [("Amount", "@@AMOUNT@@"), ("Refunded on", "@@REFUNDED_ON@@"), ("Goes back to", "The card you paid with"),
                ("When you'll see it", "Usually 5 to 10 days, depending on your bank")]},
        {"heading": "What stops now",
         "ticks": ["Your licence to use the code", "Updates and Robot Care", "Your access to the members area"]},
        {"heading": "Not what you expected?",
         "prose": ["If this refund is a surprise, or it hasn't reached you after 10 days, reply to this email and "
                   "we'll look into it."],
         "link": ("Terms of sale and refunds", TERMS)},
    ]
    html = L.render("Your refund is", "My Robot I.S.A.", "We've sent your money back to the card you paid with.", blocks,
                    footnote=FOOT, brand=L.MRI_BRAND, internal=False, label="Refund", mood=L.MOODS["sent"],
                    hero={"accent": "on its way"})
    text = ("MY ROBOT I.S.A.\nYour refund is on its way\nWe've sent your money back to the card you paid with.\n\n"
            "DOES IT NEED ME?\nPlease delete your copy of the robot's code, as the licence has now ended. Nothing else.\n\n"
            "YOUR REFUND\nAmount: @@AMOUNT@@\nRefunded on: @@REFUNDED_ON@@\nGoes back to: the card you paid with\n"
            "When you'll see it: usually 5 to 10 days, depending on your bank\n\n"
            "WHAT STOPS NOW\n- Your licence to use the code\n- Updates and Robot Care\n- Your access to the members area\n\n"
            "NOT WHAT YOU EXPECTED?\nIf this refund is a surprise, or it hasn't reached you after 10 days, reply to this "
            f"email and we'll look into it.\nTerms of sale and refunds: {TERMS}\n\n--\n" + FOOT)
    return {"subject": "Your My Robot I.S.A. refund is on its way",
            "html": _pre(html, "We've refunded your payment to the card you paid with."), "text": text}


SAMPLE = {"@@EMAIL@@": "sam@example.com", "@@PAID_ON@@": "5 January 2027", "@@UPDATES_UNTIL@@": "5 January 2028",
          "@@AMOUNT@@": "£99.00", "@@REFUNDED_ON@@": "9 January 2027"}


def main():
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    for name, t in (("member-order-founding", order(True)), ("member-order-standard", order(False)), ("member-refund", refund())):
        html = t["html"]
        for k, v in SAMPLE.items():
            html = html.replace(k, v)
        (out / f"{name}.html").write_text(html)
        print(f"{name}: {t['subject']}  ({len(html)} bytes)")


if __name__ == "__main__":
    main()
