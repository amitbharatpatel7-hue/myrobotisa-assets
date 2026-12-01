"""Build the two emails a buyer gets from us around a kit payment, from the house template (ops/lms_email.py).

  order   "You're in": the order confirmation and welcome, sent when the payment lands (checkout.session.completed).
  refund  "Your refund is on its way", sent when a kit payment is refunded (charge.refunded); two versions, for a
          member who set up their robot (how to delete their copy) and one who never did (nothing to do).

DRAFT, 1 Dec 2026. Amit's live £99 test found a buyer got no email at all: Stripe's receipts were off in live mode
(now on, for payments and refunds) and neither of these existed. Nothing sends them yet. Wiring them into the stripe
edge function waits for Amit's "send" on the wording, as every email to members does.

Why the order email carries the cancellation wording: a UK consumer buying online is owed confirmation of the
contract on a durable medium, including what they agreed about the 14-day right to cancel. The words here repeat
docs/terms.html and the tick box on docs/buy.html; if either changes, change this too. Amit to confirm the wording
with whoever advises on consumer law before the first real sale.

    python3 ops/build_member_emails.py     # previews in ops/out/member-*.html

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
         "steps": [("Start here", "Follow the QuickStart. It sets up your own copy of the robot, step by step."),
                   ("First paper trade", "Pretend money first, so you can watch it work."),
                   ("Go live when you're ready", "Real money only when you choose to. There's no rush.")]},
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
            "YOUR FIRST HOUR\n1. Start here: follow the QuickStart. It sets up your own copy of the robot, step by step.\n"
            "2. First paper trade: pretend money first, so you can watch it work.\n"
            "3. Go live when you're ready: real money only when you choose to. There's no rush.\n\n"
            "CHANGED YOUR MIND?\nYou have the legal 14-day right to cancel, and it lasts until you first open the code. "
            "You ticked to say you understand this when you paid. Cancel before opening it and we refund you in full: "
            "just reply to this email.\nThe QuickStart promise still applies after that. If you can't get to your first "
            "paper trade within 60 minutes with our help, tell us within 14 days of buying and we refund you in full.\n"
            f"Terms of sale and refunds: {TERMS}\n\n"
            f"\"{QUOTE}\"\nAmit, founder\n\n--\n" + FOOT)
    return {"subject": "You're in: your My Robot I.S.A. kit" + (" (founding member)" if founding else ""),
            "html": _pre(html, "Your payment went through. Sign in with this email to set up your robot."), "text": text}


def refund(has_copy):
    """has_copy: the member set up their robot, so a copy of the code sits in their own GitHub account (members.repo_url).
    Someone who cancels before opening the code has nothing to delete, and is told so (Amit, 1 Dec 2026: "how will a
    user know how to do this?")."""
    if has_copy:
        # The template shows a card's steps OR its prose, so the reason and the steps are two cards.
        need = [{"heading": "Does it need me?", "status": ("2 minutes", "amber"), "accent": True,
                 "prose": ["Yes, one thing. Your licence has ended, so please delete your copy of the robot. It lives in "
                           "your own GitHub account, and deleting it also stops the robot running."],
                 "link": ("Open your robot on GitHub", "@@REPO_URL@@")},
                {"heading": "How to delete it",
                 "steps": [("Open your robot on GitHub", "Use the link above, and sign in to GitHub if it asks."),
                           ("Go to Settings", "It's the last tab along the top of the page."),
                           ("Delete this repository", "Scroll to the bottom, press Delete this repository and confirm.")]}]
        need_text = ("DOES IT NEED ME?\nYes, one thing. Your licence has ended, so please delete your copy of the robot. It "
                     "lives in your own GitHub account, and deleting it also stops the robot running.\n"
                     "1. Open your robot on GitHub: @@REPO_URL@@\n2. Go to Settings, the last tab along the top of the page.\n"
                     "3. Scroll to the bottom, press Delete this repository and confirm.\n\n")
    else:
        need = [{"heading": "Does it need me?", "status": ("Nothing to do", "green"), "accent": True,
                 "prose": ["No. You hadn't set up your robot yet, so there's nothing to delete or switch off."]}]
        need_text = "DOES IT NEED ME?\nNo. You hadn't set up your robot yet, so there's nothing to delete or switch off.\n\n"
    blocks = [
        {"heading": "Your refund", "status": ("Refunded", "green"),
         "kv": [("Amount", "@@AMOUNT@@"), ("Refunded on", "@@REFUNDED_ON@@"), ("Goes back to", "The card you paid with"),
                ("Arrives in", "5 to 10 days, depending on your bank")]},
        *need,
        {"heading": "Anything wrong?",
         "prose": ["Your membership, updates and Robot Care have now ended. If this refund is a surprise, or it hasn't "
                   "reached you after 10 days, just reply to this email."],
         "link": ("Terms of sale and refunds", TERMS)},
    ]
    html = L.render("Your refund is", "My Robot I.S.A.", "We've sent your money back to the card you paid with.", blocks,
                    footnote=FOOT, brand=L.MRI_BRAND, internal=False, label="Refund", mood=L.MOODS["sent"],
                    hero={"accent": "on its way"})
    text = ("MY ROBOT I.S.A.\nYour refund is on its way\nWe've sent your money back to the card you paid with.\n\n"
            "YOUR REFUND\nAmount: @@AMOUNT@@\nRefunded on: @@REFUNDED_ON@@\nGoes back to: the card you paid with\n"
            "Arrives in: 5 to 10 days, depending on your bank\n\n" + need_text +
            "ANYTHING WRONG?\nYour membership, updates and Robot Care have now ended. If this refund is a surprise, or it "
            f"hasn't reached you after 10 days, just reply to this email.\nTerms of sale and refunds: {TERMS}\n\n--\n" + FOOT)
    return {"subject": "Your My Robot I.S.A. refund is on its way",
            "html": _pre(html, "We've refunded your payment to the card you paid with."), "text": text}


SAMPLE = {"@@EMAIL@@": "sam@example.com", "@@PAID_ON@@": "5 January 2027", "@@UPDATES_UNTIL@@": "5 January 2028",
          "@@AMOUNT@@": "£99.00", "@@REFUNDED_ON@@": "9 January 2027",
          "@@REPO_URL@@": "https://github.com/sam-example/my-robot-isa"}


def _inline_images(html):
    """Previews only: the site's images are read from docs/ and embedded, so a preview shows its robot wherever it is
    opened (a saved file or a chat preview can't always load myrobotisa.com). Real emails keep the hosted images."""
    import base64
    import re

    def swap(m):
        f = HERE.parent / "docs" / m.group(1)
        if not f.is_file():
            return m.group(0)
        return 'src="data:image/png;base64,' + base64.b64encode(f.read_bytes()).decode() + '"'
    return re.sub(r'src="https://myrobotisa\.com/([^"?]+\.png)[^"]*"', swap, html)


def main():
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    for name, t in (("member-order-founding", order(True)), ("member-order-standard", order(False)),
                    ("member-refund-with-robot", refund(True)), ("member-refund-not-set-up", refund(False))):
        html = t["html"]
        for k, v in SAMPLE.items():
            html = html.replace(k, v)
        (out / f"{name}.html").write_text(_inline_images(html))
        print(f"{name}: {t['subject']}  ({len(html)} bytes)")


if __name__ == "__main__":
    main()
