"""Build the two emails a buyer gets from us around a kit payment, from the house template (ops/lms_email.py).

  order   "You're in": the order confirmation and welcome, sent when the payment lands (checkout.session.completed).
  refund  "Your refund is on its way", sent when a kit payment is refunded (charge.refunded); two versions, for a
          member who set up their robot (how to delete their copy) and one who never did (nothing to do).

1 Dec 2026. Amit's live £99 test found a buyer got no email at all: Stripe's receipts were off in live mode (now on,
for payments and refunds) and neither of these existed. He asked for both to be wired in the same evening. The stripe
edge function runs in Deno and can't import Python, so this script renders the variants here and writes them into
ops/supabase/functions/stripe/emails.js as fixed templates (gzipped); the function only swaps in the buyer's details.
Change the words HERE, re-run, show Amit a preview, and deploy on his say-so, as with every email to members.

Why the order email carries the cancellation wording: a UK consumer buying online is owed confirmation of the
contract on a durable medium, including what they agreed about the 14-day right to cancel. The words here repeat
docs/terms.html and the tick box on docs/buy.html; if either changes, change this too. Amit to confirm the wording
with whoever advises on consumer law before the first real sale.

    python3 ops/build_member_emails.py            # writes emails.js and previews in ops/out/member-*.html
    python3 ops/build_member_emails.py --check    # exit 1 if emails.js is stale

Placeholders (@@NAME@@ etc.) are swapped per buyer by the function, as waitlist-welcome does with its unsubscribe link.
"""
import json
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


# The founder's robot (Amit's pick on 1 Dec 2026, "M2"): hustle cap, white headphones, holding a heart card. Used
# beside his line in the welcome. docs/email/robot-founder.png.
FOUNDER_ROBOT = SITE + "/email/robot-founder.png"


def _founder_avatar(html):
    """The template draws a quote's picture as a 40px bordered tile, made for the square logo. The founder robot is a
    whole figure holding a card, unreadable at that size, so here it is shown at 72px with no border. Done in this
    builder, not in the shared template, so no other email changes."""
    old = (f'<td valign="top" width="52" style="width:52px;"><img src="{FOUNDER_ROBOT}" width="40" height="40" alt="" '
           f'style="display:block;width:40px;height:40px;border-radius:11px;border:2px solid {L.GREEN};"></td>')
    new = (f'<td valign="middle" width="86" style="width:86px;"><img src="{FOUNDER_ROBOT}" width="72" height="72" alt="" '
           f'style="display:block;width:72px;height:72px;"></td>')
    assert old in html, "the template's quote markup changed: update _founder_avatar"
    return html.replace(old, new)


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
        {"quote": {"text": QUOTE, "by": "Amit, founder", "img": FOUNDER_ROBOT}},
    ]
    sub = (["You're a ", ("founding member", "gain"), ". Let's set up your robot."] if founding
           else "Your kit is ready. Let's set up your robot.")
    html = L.render("You're", "Welcome to My Robot I.S.A.", sub, blocks, footnote=FOOT, brand=L.MRI_BRAND,
                    internal=False, label="Order confirmation", mood=L.MOODS["milestone"],
                    hero={"accent": "in", "button": ("Open the members area", MEMBERS, True)})
    html = _founder_avatar(html)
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


# Amit's pick on 1 Dec 2026 ("E1"): the paper-plane robot, now also holding a bank card. docs/email/robot-refund.png.
REFUND_ROBOT = SITE + "/email/robot-refund.png"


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
         "kv": [("Amount", "@@AMOUNT@@"), ("Refunded on", "@@REFUNDED_ON@@"), ("Goes back to", "@@CARD@@"),
                ("Arrives in", "5 to 10 days, depending on your bank")]},
        *need,
        {"heading": "Anything wrong?",
         "prose": ["Your membership, updates and Robot Care have now ended. If this refund is a surprise, or it hasn't "
                   "reached you after 10 days, just reply to this email."],
         "link": ("Terms of sale and refunds", TERMS)},
    ]
    html = L.render("Your refund is", "My Robot I.S.A.", "We've sent your money back to the card you paid with.", blocks,
                    footnote=FOOT, brand=L.MRI_BRAND, internal=False, label="Refund", mood=REFUND_ROBOT,
                    hero={"accent": "on its way"})
    text = ("MY ROBOT I.S.A.\nYour refund is on its way\nWe've sent your money back to the card you paid with.\n\n"
            "YOUR REFUND\nAmount: @@AMOUNT@@\nRefunded on: @@REFUNDED_ON@@\nGoes back to: @@CARD@@\n"
            "Arrives in: 5 to 10 days, depending on your bank\n\n" + need_text +
            "ANYTHING WRONG?\nYour membership, updates and Robot Care have now ended. If this refund is a surprise, or it "
            f"hasn't reached you after 10 days, just reply to this email.\nTerms of sale and refunds: {TERMS}\n\n--\n" + FOOT)
    return {"subject": "Your My Robot I.S.A. refund is on its way",
            "html": _pre(html, "We've refunded your payment to the card you paid with."), "text": text}


def care_refund():
    """A refunded Robot Care month (Amit, 1 Dec 2026: only kit refunds sent our own email). The licence is untouched, so
    there is nothing to delete; the email says so, and points at Manage membership for whether Robot Care is on."""
    blocks = [
        {"heading": "Your refund", "status": ("Refunded", "green"),
         "kv": [("For", "Robot Care"), ("Amount", "@@AMOUNT@@"), ("Refunded on", "@@REFUNDED_ON@@"), ("Goes back to", "@@CARD@@"),
                ("Arrives in", "5 to 10 days, depending on your bank")]},
        {"heading": "Does it need me?", "status": ("Nothing to do", "green"), "accent": True,
         "prose": ["No. This refund is for Robot Care only. Your robot, your lessons and your membership carry on exactly "
                   "as before."]},
        {"heading": "Is Robot Care still on?",
         "prose": ["Manage membership shows whether Robot Care is on, and you can switch it on or off there in one tap. If "
                   "this refund is a surprise, or it hasn't reached you after 10 days, just reply to this email."],
         "link": ("Open Manage membership", MEMBERS)},
    ]
    html = L.render("Your refund is", "My Robot I.S.A.", "We've sent your Robot Care payment back to the card you paid with.",
                    blocks, footnote=FOOT, brand=L.MRI_BRAND, internal=False, label="Refund", mood=REFUND_ROBOT,
                    hero={"accent": "on its way"})
    text = ("MY ROBOT I.S.A.\nYour refund is on its way\nWe've sent your Robot Care payment back to the card you paid with.\n\n"
            "YOUR REFUND\nFor: Robot Care\nAmount: @@AMOUNT@@\nRefunded on: @@REFUNDED_ON@@\nGoes back to: @@CARD@@\n"
            "Arrives in: 5 to 10 days, depending on your bank\n\n"
            "DOES IT NEED ME?\nNo. This refund is for Robot Care only. Your robot, your lessons and your membership carry on "
            "exactly as before.\n\n"
            "IS ROBOT CARE STILL ON?\nManage membership shows whether Robot Care is on, and you can switch it on or off there "
            f"in one tap: {MEMBERS}\nIf this refund is a surprise, or it hasn't reached you after 10 days, just reply to this "
            "email.\n\n--\n" + FOOT)
    return {"subject": "Your Robot Care refund is on its way",
            "html": _pre(html, "We've refunded your Robot Care payment to the card you paid with."), "text": text}


def care_ending():
    """DRAFT for Amit, 1 Dec 2026: the reminder the members area already promises ("We email you first") before a
    founding member's free year of Robot Care ends. Preview only: nothing sends it yet, and it is not in emails.js.
    The first free years end in autumn 2027, so the sender (a daily check) can follow once the words are agreed."""
    blocks = [
        {"heading": "Does it need me?", "status": ("Only if you want it", "amber"), "accent": True,
         "prose": ["Your free year of Robot Care ends on @@CARE_UNTIL@@. If you do nothing, it simply switches off that "
                   "day and you are never charged. To keep it, use the button above: it opens your membership page, "
                   "where one tap on Switch on Robot Care takes you to pay."]},
        {"heading": "If you keep it", "status": ("£10 a month", "green"),
         "ticks": ["Robot Care keeps watching every run of your robot",
                   "When one fails, the fix is written and tested for you",
                   "A person steps in when it can't be sorted",
                   "Cancel any time in one tap, from the members area"],
         "link": ("Switch on Robot Care in the members area", MEMBERS + "#help")},
        {"heading": "If you don't",
         "prose": ["Your robot carries on running exactly as it does today. You keep your code, your lessons and your "
                   "updates. The only change is that nobody is watching for failed runs, so fixes are yours to make. "
                   "You can switch Robot Care back on whenever you like."]},
    ]
    html = L.render("Your free year", "Robot Care", ["Free until ", ("@@CARE_UNTIL@@", "gain"), ". After that it's your choice."],
                    blocks, footnote=FOOT, brand=L.MRI_BRAND, internal=False, label="Robot Care", mood=L.MOODS["reminder"],
                    hero={"accent": "ends soon", "button": ("Switch on Robot Care", MEMBERS + "#help", True)})
    return {"subject": "Your free year of Robot Care ends on @@CARE_UNTIL@@", "html": _pre(html, "Nothing is charged unless you choose to keep it."), "text": ""}


SAMPLE = {"@@EMAIL@@": "sam@example.com", "@@PAID_ON@@": "5 January 2027", "@@UPDATES_UNTIL@@": "5 January 2028",
          "@@AMOUNT@@": "£99.00", "@@REFUNDED_ON@@": "9 January 2027",
          "@@REPO_URL@@": "https://github.com/sam-example/my-robot-isa", "@@CARD@@": "Your Visa card ending 4242", "@@CARE_UNTIL@@": "14 October 2027"}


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


OUT_JS = HERE / "supabase" / "functions" / "stripe" / "emails.js"


def build_js():
    """The five templates are about 75 KB of HTML, mostly the same markup four times. They are stored gzipped (about
    6 KB) so the function stays small enough to deploy by pasting, which is how this project deploys. Gzip carries a
    checksum, so a damaged copy fails to open instead of sending a broken email; opening it is lazy and inside the
    caller's try, so a bad copy can stop these emails but never the payments."""
    import base64
    import gzip
    t = {"order_founding": order(True), "order_standard": order(False), "refund_copy": refund(True), "refund_none": refund(False),
         "refund_care": care_refund()}
    z = base64.b64encode(gzip.compress(json.dumps(t, ensure_ascii=False, sort_keys=True).encode(), 9, mtime=0)).decode()
    lines = "\n".join('  "' + z[i:i + 120] + '",' for i in range(0, len(z), 120))
    return ("// GENERATED by ops/build_member_emails.py from ops/lms_email.py (the house email template). Do not edit by hand:\n"
            "// change the words in the builder, re-run it, preview to Amit, deploy on his say-so.\n"
            "// Z is the five templates as gzipped JSON in base64 (see build_js for why).\n"
            "const Z = [\n" + lines + "\n].join(\"\");\n\n"
            "let T = null;\n"
            "async function templates() {\n"
            "  if (!T) {\n"
            "    const bytes = Uint8Array.from(atob(Z), (c) => c.charCodeAt(0));\n"
            "    T = await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream(\"gzip\"))).json();\n"
            "  }\n"
            "  return T;\n"
            "}\n\n"
            "const esc = (s) => String(s ?? \"\").replace(/[&<>\"']/g, (c) => ({ \"&\": \"&amp;\", \"<\": \"&lt;\", \">\": \"&gt;\", '\"': \"&quot;\", \"'\": \"&#39;\" }[c]));\n"
            "// One pass, so a value can never be read as another placeholder. HTML gets escaped values, plain text the raw ones.\n"
            "const fill = (s, v, f) => s.replace(/@@([A-Z_]+)@@/g, (m, k) => (k in v ? f(v[k]) : m));\n"
            "const make = (t, v) => ({ subject: t.subject, html: fill(t.html, v, esc), text: fill(t.text, v, (x) => String(x ?? \"\")) });\n\n"
            "// founding: bought at the founding price. paidOn / updatesUntil: dates as words, e.g. \"5 January 2027\".\n"
            "export async function orderEmail({ founding, email, paidOn, updatesUntil }) {\n"
            "  const t = await templates();\n"
            "  return make(founding ? t.order_founding : t.order_standard, { EMAIL: email, PAID_ON: paidOn, UPDATES_UNTIL: updatesUntil });\n"
            "}\n\n"
            "// repoUrl: the member's own copy on GitHub, if they made one. Only a github.com address is ever linked.\n"
            "// card: e.g. \"Your Visa card ending 4242\" (Amit, 1 Dec 2026), when Stripe tells us; otherwise the general wording.\n"
            "export async function refundEmail({ amount, refundedOn, repoUrl, card }) {\n"
            "  const t = await templates();\n"
            "  const copy = /^https:\\/\\/github\\.com\\/[\\w.-]+\\/[\\w.-]+\\/?$/.test(repoUrl || \"\");\n"
            "  return make(copy ? t.refund_copy : t.refund_none, { AMOUNT: amount, REFUNDED_ON: refundedOn, REPO_URL: repoUrl, CARD: card || \"The card you paid with\" });\n"
            "}\n\n"
            "// A refunded Robot Care month: nothing ends and there is nothing to delete.\n"
            "export async function careRefundEmail({ amount, refundedOn, card }) {\n"
            "  const t = await templates();\n"
            "  return make(t.refund_care, { AMOUNT: amount, REFUNDED_ON: refundedOn, CARD: card || \"The card you paid with\" });\n"
            "}\n")


def main():
    js = build_js()
    if "--check" in sys.argv:
        ok = OUT_JS.exists() and OUT_JS.read_text() == js
        print("emails.js up to date" if ok else "emails.js is stale: run python3 ops/build_member_emails.py")
        sys.exit(0 if ok else 1)
    OUT_JS.write_text(js)
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    for name, t in (("member-order-founding", order(True)), ("member-order-standard", order(False)),
                    ("member-refund-with-robot", refund(True)), ("member-refund-not-set-up", refund(False)),
                    ("member-refund-robot-care", care_refund()),
                    ("draft-robot-care-ending", care_ending())):
        html = t["html"]
        for k, v in SAMPLE.items():
            html = html.replace(k, "£10.00" if k == "@@AMOUNT@@" and "robot-care" in name else v)
        (out / f"{name}.html").write_text(_inline_images(html))
        print(f"{name}: {t['subject']}  ({len(html)} bytes)")


if __name__ == "__main__":
    main()
