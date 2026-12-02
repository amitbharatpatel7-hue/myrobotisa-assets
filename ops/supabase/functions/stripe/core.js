// stripe: payments through Night Shift Labs Ltd's Stripe account (20 Nov 2026, hub D27). The logic, with every outside
// call passed in as `d`; index.ts wires the real ones and test/core_test.mjs drives this with stubs. Plain JS so Deno
// and Node both run it.
//
// Routes (index.ts):
//   POST /stripe/checkout {item, waiver?, email?}  -> {url}   item: kit (no sign-in), renewal or robot_care (signed in)
//        with embedded: true (the kit, on /buy.html) -> {client_secret, publishable_key} for Stripe's form on our page
//   POST /stripe/portal                    -> {url}   signed in: Stripe's page for card, receipts, cancel Robot Care
//   POST /stripe/webhook                   Stripe's events, signature checked
//   POST /stripe/email-preview             -> {to, sent}   the owner only: the buyer's emails, sent to the owner
//
// Products are found by Stripe lookup key, so test and live use the same code: kit_founding (£99) while founding
// places are left, else kit_standard (£199); updates_renewal (£99, never renews); robot_care_monthly (£10 a month).

import { careRefundEmail, orderEmail, refundEmail } from "./emails.js";
import { moneyEmail } from "./money_emails.js";

export const SITE = "https://myrobotisa.com";
const MEMBERS = `${SITE}/members/`;
const ok = (body) => ({ status: 200, body: { ok: true, ...body } });
const no = (status, error, code) => ({ status, body: { ok: false, error, code } });
const londonToday = (now) => new Date(now).toLocaleDateString("en-CA", { timeZone: "Europe/London" });   // YYYY-MM-DD

// ── Checkout ───────────────────────────────────────────────────────────────────────────────────────────────────
// d: { member(user) -> row|null, memberByEmail(email) -> {plan, status}|null, founding() -> {left, sales_open}, price(lookup) -> id, stripe(path, form) -> json,
//      live: boolean, now: ms }
// Card only: Apple Pay and Google Pay ride on "card". No Klarna, Revolut Pay, Amazon Pay or Link (Amit, 20 Nov 2026).
// 21 Nov 2026: this API version refuses `payment_method_types` outright (every checkout failed with a 502 from the
// evening of 20 Nov until this fix); `allowed_payment_method_types` is the filter that replaced it.
const CARD_ONLY = { allowed_payment_method_types: ["card"] };
const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

export async function checkout(d, { item, waiver, user, embedded, email }) {
  // Test mode is for the owner and test members only: a test card must never make a stranger a member.
  // Rehearsal (22 Nov 2026, Amit): live keys before sales open behave the same way. Only the owner and test members
  // can pay, and what they pay for is recorded as a test (no founding number, no sale, sales stay closed), so real
  // cards can prove the live setup without anything going public. It ends by itself when sales open.
  const me = user ? await d.member(user) : null;
  const tester = !!(me && me.status === "active" && ["owner", "test"].includes(me.plan));
  const f = await d.founding();
  const rehearsal = !d.live || !f.sales_open;
  if (rehearsal && !tester)
    return d.live ? no(409, "Sales open in January. Join the free test drive for now.", "closed")
      : no(403, "Payments are being tested. Sales open in January.", "test-mode");
  const buyers = rehearsal ? ["founding", "standard", "owner", "test"] : ["founding", "standard"];
  const mark = d.live && rehearsal ? { rehearsal: "1" } : {};
  if (item === "kit") {
    if (waiver !== true) return no(400, "Tick the box to say you understand the 14-day right to cancel ends when you open the code.", "waiver");
    if (!rehearsal && me && ["active", "lapsed"].includes(me.status) && me.plan !== "test")
      return no(409, "You already have the kit. Manage membership is in Help and membership.", "has-kit");
    // Nobody pays for the kit twice (Amit, 21 Nov 2026): the buyer's email is checked before Stripe is involved, and
    // Stripe is given that same email so the one that pays is the one that was checked. Test members can pay again:
    // that is how the automatic refund of a second payment gets tested.
    const typed = typeof email === "string" ? email.trim().toLowerCase() : "";
    if (typed && !EMAIL.test(typed)) return no(400, "That email doesn't look right. Check it and try again.", "email");
    const buyer = typed || (d.live && user?.email) || "";
    if (d.live && !buyer) return no(400, "Enter your email first.", "email");
    if (buyer) {
      const held = await d.memberByEmail(buyer);
      if (held && ["active", "lapsed"].includes(held.status) && held.plan !== "test")
        return no(409, "This email already has the kit, so there is nothing to pay. Sign in to the members area.", "has-kit");
    }
    const plan = f.left > 0 ? "founding" : "standard";
    const waiverAt = new Date(d.now).toISOString();
    const meta = { item: "kit", plan, waiver_at: waiverAt, ...mark };
    const s = await d.stripe("checkout/sessions", {
      mode: "payment", locale: "en-GB", ...CARD_ONLY,
      line_items: [{ price: await d.price(plan === "founding" ? "kit_founding" : "kit_standard"), quantity: 1 }],
      customer_creation: "always", ...(buyer ? { customer_email: buyer } : {}),
      metadata: meta, payment_intent_data: { metadata: meta },
      custom_text: { submit: { message: "You agreed that opening the code ends your 14-day right to cancel. The QuickStart promise still applies: see our terms." } },
      // On our page Stripe's form sits in a white card, so its own summary panel is white too (not the brand purple).
      ...(embedded ? { ui_mode: "embedded_page", return_url: `${SITE}/buy.html?done={CHECKOUT_SESSION_ID}`,
        branding_settings: { background_color: "#ffffff", display_name: "My Robot I.S.A." } }
        : { success_url: `${MEMBERS}?welcome=1&session_id={CHECKOUT_SESSION_ID}`, cancel_url: `${SITE}/buy.html?checkout=cancelled` }),
    });
    if (embedded) return d.pk && s.client_secret ? ok({ client_secret: s.client_secret, publishable_key: d.pk, plan })
      : no(503, "Payments aren't set up yet.", "no-key");
    return ok({ url: s.url, plan });
  }
  if (item !== "renewal" && item !== "robot_care") return no(400, "Choose something to buy.", "item");
  if (!user) return no(401, "Sign in again.", "auth");
  const m = me;
  if (!m || !["active", "lapsed"].includes(m.status) || !buyers.includes(m.plan))
    return no(403, "This is for members with the kit.", "not-member");
  const customer = m.stripe_customer_id ? { customer: m.stripe_customer_id } : { customer_email: m.email, customer_creation: "always" };
  const meta = { item, member_id: m.id, ...mark };
  if (item === "renewal") {
    const s = await d.stripe("checkout/sessions", {
      mode: "payment", locale: "en-GB", ...CARD_ONLY, ...customer,
      line_items: [{ price: await d.price("updates_renewal"), quantity: 1 }],
      metadata: meta, payment_intent_data: { metadata: meta },
      success_url: `${MEMBERS}?renewed=1`, cancel_url: MEMBERS,
    });
    return ok({ url: s.url });
  }
  const today = londonToday(d.now);
  if (m.robot_care && m.robot_care_until && m.robot_care_until >= today && !m.robot_care_sub_id)
    return no(409, `Your free year of Robot Care runs until ${m.robot_care_until}. We'll email you before it ends.`, "free-year");
  if (m.robot_care_sub_id && ["active", "trialing", "past_due"].includes(m.robot_care_sub_status))
    return no(409, "Robot Care is already on. Manage it from Manage membership.", "has-care");
  const { customer_creation, ...subCustomer } = customer;   // subscription mode always makes a customer
  const s = await d.stripe("checkout/sessions", {
    mode: "subscription", locale: "en-GB", ...CARD_ONLY, ...subCustomer,
    line_items: [{ price: await d.price("robot_care_monthly"), quantity: 1 }],
    metadata: meta, subscription_data: { metadata: meta },
    success_url: `${MEMBERS}?robot_care=on`, cancel_url: MEMBERS,
  });
  return ok({ url: s.url });
}

// ── Customer portal ────────────────────────────────────────────────────────────────────────────────────────────
export async function portal(d, { user }) {
  if (!user) return no(401, "Sign in again.", "auth");
  const m = await d.member(user);
  if (!m?.stripe_customer_id) return no(404, "There's nothing to manage yet: no payments on this account.", "no-customer");
  const s = await d.stripe("billing_portal/sessions", { customer: m.stripe_customer_id, return_url: MEMBERS });
  return ok({ url: s.url });
}

// ── Webhook ────────────────────────────────────────────────────────────────────────────────────────────────────
// Stripe-Signature: t=<unix>,v1=<hex hmac-sha256 of "t.body"> (docs.stripe.com/webhooks#verify-manually).
export async function verify(hmacHex, secret, header, body, nowMs, tolerance = 300) {
  const parts = Object.fromEntries(String(header || "").split(",").map((p) => p.split("=")).filter((p) => p.length === 2)
    .map(([k, v]) => [k.trim(), v.trim()]));
  const sigs = String(header || "").split(",").filter((p) => p.trim().startsWith("v1=")).map((p) => p.trim().slice(3));
  const t = Number(parts.t);
  if (!t || !sigs.length) return false;
  if (Math.abs(nowMs / 1000 - t) > tolerance) return false;
  const want = await hmacHex(secret, `${t}.${body}`);
  return sigs.some((s) => s.length === want.length && timingSafe(s, want));
}
function timingSafe(a, b) { let x = 0; for (let i = 0; i < a.length; i++) x |= a.charCodeAt(i) ^ b.charCodeAt(i); return x === 0; }

const day = (unix) => unix ? new Date(unix * 1000).toLocaleDateString("en-CA", { timeZone: "Europe/London" }) : null;
const firstName = (name) => String(name || "").trim().split(/\s+/)[0] || null;

// The two emails a buyer gets from us (1 Dec 2026: Amit's live £99 test showed a buyer got none). Built in
// ops/build_member_emails.py. An email that fails must never fail the webhook: the membership or the refund has already
// been recorded, and a 500 would only make Stripe send the event again. example.com is the payments simulation.
const longDate = (ms) => new Date(ms).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "Europe/London" });
const pounds = (pence) => "£" + (Number(pence || 0) / 100).toFixed(2);
// "Your Visa card ending 4242", from the refunded charge. Only the brand and last four digits, which Stripe shows on
// its own receipts; null when the payment wasn't a card or Stripe didn't say.
const BRANDS = { amex: "American Express", visa: "Visa", mastercard: "Mastercard", maestro: "Maestro", discover: "Discover", diners: "Diners Club", jcb: "JCB", unionpay: "UnionPay" };
export function cardLine(charge) {
  const c = charge?.payment_method_details?.card;
  if (!c || !/^\d{4}$/.test(String(c.last4 || ""))) return null;
  const brand = BRANDS[String(c.brand || "").toLowerCase()];
  return `Your ${brand ? brand + " card" : "card"} ending ${c.last4}`;
}
async function mail(d, kind, key, to, make) {
  try {
    const addr = String(to || "").trim().toLowerCase();
    if (!d.email || !EMAIL.test(addr) || /@example\.(com|org|net)$/.test(addr)) return false;
    return !!(await d.email(kind, key, addr, await make()));
  } catch (e) { d.log("stripe: the " + kind + " email was NOT sent:", String(e)); return false; }
}

// ── The owner's payments email ─────────────────────────────────────────────────────────────────────────────────
// 1 Dec 2026, Amit: one email to him the moment money moves (a payment, a full refund, a Robot Care cancellation with
// the reason given in Stripe's portal), each with the running total, test payments on their own line. Every event is
// recorded in admin.money first (stripe_money); a repeat of an event records nothing and sends nothing. Optional: it
// runs only when d.ownerEmail is wired (index.ts), and like the buyer's emails it can never fail the webhook.
const REASONS = { too_expensive: "Too expensive", missing_features: "Missing features", switched_service: "Switched to something else",
  unused: "Not using it enough", customer_service: "Customer service", too_complex: "Too complicated", low_quality: "Quality",
  other: "Other" };
const londonTime = (ms) => new Date(ms).toLocaleString("en-GB", { day: "numeric", month: "long", year: "numeric", hour: "2-digit",
  minute: "2-digit", timeZone: "Europe/London", timeZoneName: "short" }).replace(" at ", ", ");
const gbp = (pence) => "£" + (Number(pence || 0) / 100).toLocaleString("en-GB", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const n = (k, one, many) => `${k} ${k === 1 ? one : many}`;
const WHAT = { kit: "Kit", renewal: "A year of updates", robot_care: "Robot Care, a month" };

async function money(d, row, words) {
  if (!d.ownerEmail) return false;
  try {
    const t = await d.rpc("stripe_money", { p_ref: row.ref, p_kind: row.kind, p_amount: row.amount, p_real: !!row.real,
      p_email: row.email || null, p_detail: row.detail || null, p_orig: row.orig || null });
    if (!t?.new) return false;
    const to = await d.ownerEmail();
    if (!to || !d.email) return false;
    const test = !t.real;
    const v = { ...words(test),
      GROSS: `${gbp(t.gross)} from ${n(t.payments, "payment", "payments")}`, REFUNDED: `${gbp(t.refunded)} (${t.refunds})`,
      NET: gbp(t.gross - t.refunded), KITS: String(t.kits), CARE: String(t.care),
      TEST: `${gbp(t.test_net)} net, from ${n(t.test_payments, "payment", "payments")}` };
    v.DETAIL += test ? " (test)" : "";
    return !!(await d.email("money", row.ref, to, await moneyEmail(row.mail, v)));
  } catch (e) { d.log("stripe: the payments email was NOT sent:", String(e)); return false; }
}
const paid = (what, amount, who, at) => (test) => ({ DETAIL: `${what} paid, ${gbp(amount)}`, HEADLINE: `${gbp(amount)} in`,
  SUB: `${what}, from ${who || "an unknown buyer"}.`, PILL: test ? "Test payment" : "Real sale", WHAT: what,
  AMOUNT: gbp(amount), WHO: who || "Not given", WHEN: londonTime(at) });

// ── Email preview ──────────────────────────────────────────────────────────────
// POST /stripe/email-preview, the owner only (1 Dec 2026, Amit: "send to me so I can see for myself"): every version of
// the buyer's emails goes to the owner's own address with sample details, so wording can be judged in a real inbox
// without paying for anything. It can't send to anyone else.
export async function preview(d, { user }) {
  const me = user ? await d.member(user) : null;
  if (!me || me.status !== "active" || me.plan !== "owner") return no(403, "Owner only.", "not-owner");
  const yr = new Date(d.now); yr.setUTCFullYear(yr.getUTCFullYear() + 1);
  const o = { email: me.email, paidOn: longDate(d.now), updatesUntil: longDate(yr.getTime()) };
  const f = { amount: "£99.00", refundedOn: longDate(d.now), card: "Your Visa card ending 4242" };
  const all = [["order-founding", () => orderEmail({ ...o, founding: true })], ["order-standard", () => orderEmail({ ...o, founding: false })],
    ["refund-with-robot", () => refundEmail({ ...f, repoUrl: "https://github.com/your-name/my-robot-isa" })], ["refund-not-set-up", () => refundEmail({ ...f, repoUrl: null })],
    ["refund-robot-care", () => careRefundEmail({ ...f, amount: "£10.00" })]];
  const sent = [];
  for (const [name, make] of all) {
    try { const m = await make(); if (await d.email("preview", `${name}-${d.now}`, me.email, { ...m, subject: "[Preview] " + m.subject })) sent.push(name); }
    catch (e) { d.log("stripe: preview " + name + " not sent:", String(e)); }
  }
  return ok({ to: me.email, sent });
}

// d: { rpc(name, args) -> json, stripe(path, form, method) -> json, log,
//      email(kind, key, to, {subject, html, text}) -> sent?, memberById(id) -> {email, repo_url}|null,
//      memberByCustomer(cus) -> {email, plan, robot_care_sub_id}|null, ownerEmail() -> address|null }   (the last four optional)
export async function handle(d, event) {
  const at = event.created ? event.created * 1000 : Date.now();
  if (!(await d.rpc("stripe_event_claim", { p_id: event.id, p_type: event.type }))) return ok({ repeat: true });
  const o = event.data?.object || {};
  // A live payment made during the rehearsal is recorded as a test: it takes no founding number and is not a sale.
  const live = !!event.livemode && (event.data?.object?.metadata || {}).rehearsal !== "1";
  if (event.type === "checkout.session.completed" || event.type === "checkout.session.async_payment_succeeded") {
    if (o.payment_status !== "paid" && o.mode !== "subscription") return ok({ waiting: o.payment_status });
    const meta = o.metadata || {};
    if (meta.item === "kit") {
      const r = await d.rpc("stripe_kit_paid", {
        p_email: o.customer_details?.email || o.customer_email, p_first_name: firstName(o.customer_details?.name),
        p_plan: meta.plan, p_customer: o.customer, p_session: o.id, p_payment_intent: o.payment_intent,
        p_amount: o.amount_total, p_waiver_at: meta.waiver_at || null, p_live: live });
      if (r?.note) d.log("stripe: for the owner:", r.note);
      // The safety net: this email already held a licence when the money arrived (a second tab, or a session opened
      // before they joined). The licence is untouched; the second payment goes straight back.
      if (r?.duplicate && o.payment_intent) {
        const who = o.customer_details?.email || o.customer_email;
        await money(d, { mail: "payment", ref: `pi:${o.payment_intent}`, kind: "kit", amount: o.amount_total, real: live, email: who,
          detail: "second payment, sent straight back" }, paid("Kit, a second payment (being refunded automatically)", o.amount_total, who, at));
        try {
          await d.stripe("refunds", { payment_intent: o.payment_intent, reason: "duplicate", metadata: { why: "second kit payment", member_id: r.member_id || "" } });
          return ok({ kit: r, refunded: true });
        } catch (e) { d.log("stripe: a second kit payment was NOT refunded, do it by hand:", o.payment_intent, String(e)); return ok({ kit: r, refunded: false }); }
      }
      // The order confirmation and welcome. Not for a repeat of a payment already recorded.
      const to = o.customer_details?.email || o.customer_email;
      const yr = new Date(at); yr.setUTCFullYear(yr.getUTCFullYear() + 1);
      const emailed = r?.repeat ? false : await mail(d, "order", event.id, to, () => orderEmail({
        founding: meta.plan === "founding", email: String(to).trim().toLowerCase(), paidOn: longDate(at), updatesUntil: longDate(yr.getTime()) }));
      const plan = meta.plan === "founding" ? "founding price" : "standard price";
      const told = r?.repeat ? false : await money(d, { mail: "payment", ref: `pi:${o.payment_intent || o.id}`, kind: "kit", amount: o.amount_total,
        real: live, email: to, detail: r?.duplicate ? "second payment, sent straight back" : meta.plan }, paid(`Kit, ${plan}`, o.amount_total, to, at));
      return ok({ kit: r, emailed, told });
    }
    if (meta.item === "renewal") {
      const renewal = await d.rpc("stripe_renewal_paid", { p_member: meta.member_id, p_customer: o.customer,
        p_session: o.id, p_payment_intent: o.payment_intent, p_amount: o.amount_total, p_live: live });
      const who = o.customer_details?.email || o.customer_email;
      const told = await money(d, { mail: "payment", ref: `pi:${o.payment_intent || o.id}`, kind: "renewal", amount: o.amount_total,
        real: live, email: who }, paid(WHAT.renewal, o.amount_total, who, at));
      return ok({ renewal, told });
    }
    if (meta.item === "robot_care" && o.subscription) {
      const sub = await d.stripe(`subscriptions/${o.subscription}`, null, "GET");
      return ok({ care: await careFromSub(d, sub) });
    }
    return ok({ ignored: meta.item || "no item" });
  }
  if (event.type.startsWith("customer.subscription.")) {
    // Events can arrive out of order, so read the subscription as it stands now and never trust an old snapshot.
    let sub = o;
    try { sub = await d.stripe(`subscriptions/${o.id}`, null, "GET"); } catch (e) { d.log("stripe: using the event's copy of", o.id, String(e)); }
    const care = await careFromSub(d, sub);
    let told = false;
    if (sub.metadata?.member_id && (sub.cancel_at_period_end || sub.cancel_at || sub.status === "canceled")) {
      const why = sub.cancellation_details || {};
      const reason = REASONS[why.feedback] || (why.reason === "payment_failed" ? "Payment failed" : why.reason === "cancellation_requested" ? "Didn't say" : "Didn't say");
      const comment = String(why.comment || "").trim().slice(0, 500);
      const ends = sub.status === "canceled" ? day(sub.ended_at || sub.canceled_at) : day(sub.cancel_at || sub.items?.data?.[0]?.current_period_end || sub.current_period_end);
      const real = !!(event.livemode ?? sub.livemode) && sub.metadata.rehearsal !== "1";
      let who = null;
      try { who = d.memberByCustomer ? (await d.memberByCustomer(sub.customer))?.email : null; } catch { /* the email still goes */ }
      told = await money(d, { mail: "cancel", ref: `cancel:${sub.id}`, kind: "care_cancel", amount: 0, real, email: who,
        detail: comment ? `${reason}: ${comment}` : reason }, (test) => ({ DETAIL: `Robot Care cancelled: ${reason}`,
        HEADLINE: "Robot Care cancelled", SUB: `${who || "A member"} cancelled Robot Care.`, PILL: test ? "Test" : "Cancelled",
        REASON: reason, COMMENT: comment || "Nothing written", WHO: who || "Not known", ENDS: ends ? longDate(Date.parse(ends + "T12:00:00Z")) : "Not known" }));
    }
    return ok({ care, told });
  }
  // A Robot Care month paid (the first and every one after). Only subscriptions this function made (member_id).
  if (event.type === "invoice.paid") {
    const subId = o.parent?.subscription_details?.subscription || o.subscription;
    if (!subId || !(o.amount_paid > 0)) return ok({ ignored: "no subscription payment" });
    let sub = null;
    try { sub = await d.stripe(`subscriptions/${subId}`, null, "GET"); } catch (e) { d.log("stripe: could not read", subId, String(e)); }
    if (!sub?.metadata?.member_id) return ok({ ignored: "not ours" });
    const real = !!event.livemode && sub.metadata.rehearsal !== "1";
    const who = o.customer_email;
    const told = await money(d, { mail: "payment", ref: `in:${o.id}`, kind: "robot_care", amount: o.amount_paid, real, email: who,
      detail: o.billing_reason === "subscription_create" ? "first month" : "monthly" }, paid(WHAT.robot_care, o.amount_paid, who, at));
    return ok({ care_paid: true, told });
  }
  if (event.type === "charge.refunded") {
    if (!o.refunded) return ok({ partial: true });   // only a full refund ends anything
    const r = await d.rpc("stripe_refunded", { p_payment_intent: o.payment_intent });
    // A refunded kit ends the licence, so the buyer is told, with how to delete their copy if they made one. A second
    // kit payment sent straight back (kit_duplicate) and a renewal leave the licence alone and get Stripe's receipt only.
    let emailed = false;
    if (r?.known && r.item === "kit" && r.member_id && d.memberById) {
      let m = null;
      try { m = await d.memberById(r.member_id); } catch (e) { d.log("stripe: could not read the refunded member:", String(e)); }
      if (m) emailed = await mail(d, "refund", event.id, m.email, () => refundEmail({ amount: pounds(o.amount_refunded ?? o.amount), refundedOn: longDate(at), repoUrl: m.repo_url, card: cardLine(o) }));
    }
    // A Robot Care month is not in admin.purchases (the subscription is the record), so its refund comes back unknown.
    // The charge's Stripe customer finds the member; only someone who has had a Robot Care subscription is written to,
    // and nothing about their membership changes (Amit, 1 Dec 2026: a Robot Care refund sent nothing from us).
    if (!r?.known && o.customer && d.memberByCustomer) {
      let m = null;
      try { m = await d.memberByCustomer(o.customer); } catch (e) { d.log("stripe: could not read the member for a refund:", String(e)); }
      if (m?.robot_care_sub_id) emailed = await mail(d, "care-refund", event.id, m.email, () => careRefundEmail({ amount: pounds(o.amount_refunded ?? o.amount), refundedOn: longDate(at), card: cardLine(o) }));
    }
    // Recorded for the running total. A refund of a recorded payment is as real as that payment was; otherwise it is
    // real only in live mode, outside the rehearsal, for a member who isn't the owner or a test account.
    let m2 = null;
    try { m2 = o.customer && d.memberByCustomer ? await d.memberByCustomer(o.customer) : null; } catch { /* still recorded */ }
    const what = r?.known ? (r.item === "kit" ? "Kit" : WHAT[r.item] || r.item) : m2?.robot_care_sub_id ? WHAT.robot_care : "A payment";
    const amt = o.amount_refunded ?? o.amount;
    const who = m2?.email || o.billing_details?.email || o.receipt_email;
    const told = await money(d, { mail: "refund", ref: `re:${o.id || o.payment_intent}`, kind: "refund", amount: -amt, orig: o.payment_intent ? `pi:${o.payment_intent}` : null,
      real: !!event.livemode && (o.metadata || {}).rehearsal !== "1" && !(m2 && ["owner", "test"].includes(m2.plan)), email: who, detail: r?.item || (m2?.robot_care_sub_id ? "robot_care" : null) },
      (test) => ({ DETAIL: `Refund, ${gbp(amt)}`, HEADLINE: `${gbp(amt)} refunded`, SUB: `${what}, refunded to ${who || "the buyer"}.`,
        PILL: test ? "Test refund" : "Refunded", WHAT: what, AMOUNT: gbp(amt), WHO: who || "Not known", WHEN: londonTime(at) }));
    return ok({ refund: r, emailed, told });
  }
  return ok({ ignored: event.type });
}

async function careFromSub(d, sub) {
  const member = sub.metadata?.member_id;
  if (!member) return { ignored: "no member_id" };
  const item = sub.items?.data?.[0];
  const periodEnd = item?.current_period_end ?? sub.current_period_end;
  const end = sub.status === "canceled" ? day(sub.ended_at || sub.canceled_at) : sub.cancel_at_period_end ? day(sub.cancel_at || periodEnd) : null;
  return d.rpc("stripe_care_sub", { p_member: member, p_customer: sub.customer, p_sub: sub.id, p_status: sub.status, p_end: end });
}

// Stripe's API takes form encoding with brackets for nesting: line_items[0][price]=...
export function form(obj, prefix = "", out = new URLSearchParams()) {
  for (const [k, v] of Object.entries(obj || {})) {
    if (v === undefined || v === null) continue;
    const key = prefix ? `${prefix}[${k}]` : k;
    if (typeof v === "object") form(v, key, out); else out.append(key, String(v));
  }
  return out;
}
