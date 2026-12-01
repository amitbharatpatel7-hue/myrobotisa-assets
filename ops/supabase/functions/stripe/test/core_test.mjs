// stripe/core.js with stubs (20 Nov 2026). No network.   node ops/supabase/functions/stripe/test/core_test.mjs
import assert from "node:assert/strict";
import { createHmac } from "node:crypto";
import * as core from "../core.js";

let passed = 0;
const t = async (name, f) => { await f(); passed++; console.log("ok  ", name); };
const hmacHex = async (k, m) => createHmac("sha256", k).update(m).digest("hex");
const NOW = Date.parse("2026-11-20T15:00:00Z");

function world({ left = 37, open = true, live = true, m = null, held = null } = {}) {
  const calls = [];
  return { calls, d: {
    live, now: NOW, pk: "pk_test_x",
    founding: async () => ({ left, sales_open: open }),
    member: async () => m,
    memberByEmail: async (e) => { calls.looked = e; return held; },
    price: async (k) => `price_${k}`,
    stripe: async (path, params) => { calls.push({ path, params }); return { url: `https://checkout.stripe.com/${path}`, id: "cs_1", client_secret: "cs_1_secret" }; },
  } };
}
const member = (o = {}) => ({ id: "m1", email: "a@x.com", plan: "founding", status: "active", stripe_customer_id: "cus_1",
  robot_care: false, robot_care_until: null, robot_care_sub_id: null, robot_care_sub_status: null, ...o });

await t("kit: founding price while places are left, standard after; waiver recorded in metadata", async () => {
  let w = world({ left: 3 });
  let r = await core.checkout(w.d, { item: "kit", waiver: true, user: null, email: "new@x.com" });
  assert.equal(r.status, 200); assert.equal(r.body.plan, "founding");
  assert.equal(w.calls[0].params.line_items[0].price, "price_kit_founding");
  assert.equal(w.calls[0].params.metadata.waiver_at, new Date(NOW).toISOString());
  assert.equal(w.calls[0].params.payment_intent_data.metadata.plan, "founding");
  w = world({ left: 0 });
  r = await core.checkout(w.d, { item: "kit", waiver: true, user: null, email: "new@x.com" });
  assert.equal(r.body.plan, "standard"); assert.equal(w.calls[0].params.line_items[0].price, "price_kit_standard");
});

await t("kit, embedded: Stripe's form on our page gets a client secret and the publishable key, and a return_url", async () => {
  const w = world({ left: 3 });
  const r = await core.checkout(w.d, { item: "kit", waiver: true, user: null, embedded: true, email: "new@x.com" });
  assert.equal(r.body.client_secret, "cs_1_secret"); assert.equal(r.body.publishable_key, "pk_test_x"); assert.equal(r.body.url, undefined);
  const p = w.calls[0].params;
  assert.equal(p.ui_mode, "embedded_page"); assert.equal(p.branding_settings.background_color, "#ffffff"); assert.match(p.return_url, /buy\.html\?done=\{CHECKOUT_SESSION_ID\}$/); assert.equal(p.success_url, undefined);
  w.d.pk = "";
  assert.equal((await core.checkout(w.d, { item: "kit", waiver: true, embedded: true, email: "new@x.com" })).body.code, "no-key");
});

await t("kit: no tick, no checkout; closed in live mode before sales open, open in test mode", async () => {
  assert.equal((await core.checkout(world().d, { item: "kit", waiver: false })).body.code, "waiver");
  assert.equal((await core.checkout(world({ open: false, live: true }).d, { item: "kit", waiver: true })).body.code, "closed");
  // test mode: strangers and ordinary members are refused; the owner or a test member may buy even before sales open
  assert.equal((await core.checkout(world({ live: false }).d, { item: "kit", waiver: true })).body.code, "test-mode");
  assert.equal((await core.checkout(world({ live: false, m: member() }).d, { item: "kit", waiver: true, user: { id: "u" } })).body.code, "test-mode");
  assert.equal((await core.checkout(world({ open: false, live: false, m: member({ plan: "owner" }) }).d, { item: "kit", waiver: true, user: { id: "u" } })).status, 200);
  assert.equal((await core.checkout(world({ live: false, m: member({ plan: "test" }) }).d, { item: "renewal", user: { id: "u" } })).status, 200);
});

await t("kit: a signed-in member who already has it is stopped", async () => {
  const r = await core.checkout(world({ m: member() }).d, { item: "kit", waiver: true, user: { id: "u", email: "a@x.com" } });
  assert.equal(r.body.code, "has-kit");
});

await t("kit: the email is checked before payment, so nobody pays twice; Stripe gets the same email", async () => {
  // signed out, live: no email, no checkout
  assert.equal((await core.checkout(world().d, { item: "kit", waiver: true, user: null })).body.code, "email");
  assert.equal((await core.checkout(world().d, { item: "kit", waiver: true, user: null, email: "not an email" })).body.code, "email");
  // an email that already holds a licence (paid, early adopter, owner, lapsed) is refused and Stripe is never called
  for (const held of [{ plan: "founding", status: "active" }, { plan: "standard", status: "lapsed" }, { plan: "early", status: "active" }, { plan: "owner", status: "active" }]) {
    const w = world({ held });
    const r = await core.checkout(w.d, { item: "kit", waiver: true, user: null, email: " Held@X.com " });
    assert.equal(r.body.code, "has-kit"); assert.equal(w.calls.length, 0); assert.equal(w.calls.looked, "held@x.com");
  }
  // refunded or deleted rows, and brand new emails, can buy; the checked email is the one Stripe locks in
  for (const held of [null, { plan: "founding", status: "refunded" }, { plan: "standard", status: "deleted" }]) {
    const w = world({ held });
    const r = await core.checkout(w.d, { item: "kit", waiver: true, user: null, email: "Back@X.com" });
    assert.equal(r.status, 200); assert.equal(w.calls[0].params.customer_email, "back@x.com");
  }
  // signed in, live, nothing typed: their sign-in email is used and checked
  const w = world({ held: null });
  await core.checkout(w.d, { item: "kit", waiver: true, user: { id: "u", email: "me@x.com" } });
  assert.equal(w.calls.looked, "me@x.com"); assert.equal(w.calls[0].params.customer_email, "me@x.com");
  // test mode: a test member's email may pay again (that exercises the automatic refund); a real member's may not
  const o = member({ plan: "owner" });
  assert.equal((await core.checkout(world({ live: false, m: o, held: { plan: "test", status: "active" } }).d, { item: "kit", waiver: true, user: { id: "u" }, email: "t@x.com" })).status, 200);
  assert.equal((await core.checkout(world({ live: false, m: o, held: { plan: "owner", status: "active" } }).d, { item: "kit", waiver: true, user: { id: "u" }, email: "a@x.com" })).body.code, "has-kit");
});

await t("renewal and Robot Care need a signed-in member with the kit", async () => {
  assert.equal((await core.checkout(world().d, { item: "renewal", user: null })).body.code, "auth");
  assert.equal((await core.checkout(world({ m: member({ plan: "early" }) }).d, { item: "renewal", user: { id: "u" } })).body.code, "not-member");
  const w = world({ m: member() });
  const r = await core.checkout(w.d, { item: "renewal", user: { id: "u" } });
  assert.equal(r.status, 200); assert.equal(w.calls[0].params.customer, "cus_1");
  assert.equal(w.calls[0].params.line_items[0].price, "price_updates_renewal");
  assert.equal(w.calls[0].params.metadata.member_id, "m1");
});

await t("Robot Care: refused during the free year or when already paying; subscription otherwise", async () => {
  let r = await core.checkout(world({ m: member({ robot_care: true, robot_care_until: "2027-11-20" }) }).d, { item: "robot_care", user: { id: "u" } });
  assert.equal(r.body.code, "free-year");
  r = await core.checkout(world({ m: member({ robot_care_sub_id: "sub_1", robot_care_sub_status: "active" }) }).d, { item: "robot_care", user: { id: "u" } });
  assert.equal(r.body.code, "has-care");
  const w = world({ m: member({ stripe_customer_id: null, robot_care: true, robot_care_until: "2026-11-01" }) });
  r = await core.checkout(w.d, { item: "robot_care", user: { id: "u" } });
  assert.equal(r.status, 200);
  const p = w.calls[0].params;
  assert.equal(p.mode, "subscription"); assert.equal(p.customer_email, "a@x.com"); assert.equal(p.customer_creation, undefined);
  assert.equal(p.subscription_data.metadata.member_id, "m1");
});

await t("portal: only with a Stripe customer", async () => {
  assert.equal((await core.portal(world({ m: member({ stripe_customer_id: null }) }).d, { user: { id: "u" } })).body.code, "no-customer");
  const w = world({ m: member() });
  const r = await core.portal(w.d, { user: { id: "u" } });
  assert.equal(r.status, 200); assert.equal(w.calls[0].path, "billing_portal/sessions");
});

await t("signature: right secret and fresh passes; wrong secret, old timestamp or junk fail", async () => {
  const body = '{"id":"evt_1"}', ts = Math.floor(NOW / 1000);
  const sig = await hmacHex("whsec_a", `${ts}.${body}`);
  assert.equal(await core.verify(hmacHex, "whsec_a", `t=${ts},v1=${sig}`, body, NOW), true);
  assert.equal(await core.verify(hmacHex, "whsec_a", `t=${ts},v1=bad,v1=${sig}`, body, NOW), true, "any v1 may match");
  assert.equal(await core.verify(hmacHex, "whsec_b", `t=${ts},v1=${sig}`, body, NOW), false);
  assert.equal(await core.verify(hmacHex, "whsec_a", `t=${ts},v1=${sig}`, body, NOW + 301000), false);
  assert.equal(await core.verify(hmacHex, "whsec_a", `t=${ts},v1=${sig}`, body + " ", NOW), false);
  assert.equal(await core.verify(hmacHex, "whsec_a", "nonsense", body, NOW), false);
});

function hooks() {
  const seen = new Set(), rpcs = [];
  const h = { rpcs, sub: null };
  h.d = { log: () => {},
    rpc: async (name, args) => { rpcs.push({ name, args }); if (name === "stripe_event_claim") { const n = !seen.has(args.p_id); seen.add(args.p_id); return n; } return { done: name }; },
    stripe: async () => h.sub || { id: "sub_1", customer: "cus_1", status: "active", cancel_at_period_end: false, metadata: { member_id: "m1" } } };
  return h;
}

await t("rehearsal: live keys before sales open let only the owner and test members pay, marked as a rehearsal", async () => {
  const owner = member({ plan: "owner", email: "o@x.com" }), stranger = member({ plan: "founding" });
  // nobody signed in, or a real member: closed, Stripe never called
  for (const m of [null, stranger]) {
    const w = world({ live: true, open: false, m });
    for (const item of ["kit", "renewal", "robot_care"]) {
      const r = await core.checkout(w.d, { item, waiver: true, user: m ? { id: "u" } : null, email: "n@x.com" });
      assert.equal(r.body.code, "closed", item); 
    }
    assert.equal(w.calls.length, 0);
  }
  // the owner can buy the kit with a fresh email (not their own: that already has it), renew and start Robot Care
  let w = world({ live: true, open: false, m: owner, held: null });
  let r = await core.checkout(w.d, { item: "kit", waiver: true, user: { id: "u", email: "o@x.com" }, email: "live1@x.com" });
  assert.equal(r.status, 200); assert.equal(w.calls[0].params.metadata.rehearsal, "1"); assert.equal(w.calls[0].params.payment_intent_data.metadata.rehearsal, "1");
  w = world({ live: true, open: false, m: owner, held: { plan: "owner", status: "active" } });
  assert.equal((await core.checkout(w.d, { item: "kit", waiver: true, user: { id: "u" }, email: "o@x.com" })).body.code, "has-kit");
  w = world({ live: true, open: false, m: owner });
  r = await core.checkout(w.d, { item: "renewal", user: { id: "u" } });
  assert.equal(r.status, 200); assert.equal(w.calls[0].params.metadata.rehearsal, "1");
  w = world({ live: true, open: false, m: owner });
  r = await core.checkout(w.d, { item: "robot_care", user: { id: "u" } });
  assert.equal(r.status, 200); assert.equal(w.calls[0].params.subscription_data.metadata.rehearsal, "1");
  // once sales open the rehearsal ends by itself: the owner is refused like anyone with the kit, and nothing is marked
  w = world({ live: true, open: true, m: owner });
  assert.equal((await core.checkout(w.d, { item: "kit", waiver: true, user: { id: "u" }, email: "fresh@x.com" })).body.code, "has-kit");
  assert.equal((await core.checkout(w.d, { item: "renewal", user: { id: "u" } })).body.code, "not-member");
  w = world({ live: true, open: true, m: null, held: null });
  await core.checkout(w.d, { item: "kit", waiver: true, user: null, email: "buyer@x.com" });
  assert.equal(w.calls[0].params.metadata.rehearsal, undefined);
  // test mode never marks anything (test payments are tests already)
  w = world({ live: false, open: true, m: owner, held: null });
  await core.checkout(w.d, { item: "kit", waiver: true, user: { id: "u" }, email: "t@x.com" });
  assert.equal(w.calls[0].params.metadata.rehearsal, undefined);
});

await t("rehearsal: a live payment marked as a rehearsal is recorded as a test; an unmarked live one is real", async () => {
  const ev = (id, meta) => ({ id, type: "checkout.session.completed", livemode: true, data: { object: { id: "cs_" + id, mode: "payment",
    payment_status: "paid", customer: "cus_r", payment_intent: "pi_" + id, amount_total: 9900, customer_details: { email: "r@x.com", name: "R" }, metadata: meta } } });
  let h = hooks();
  await core.handle(h.d, ev("r1", { item: "kit", plan: "founding", rehearsal: "1" }));
  assert.equal(h.rpcs.find((x) => x.name === "stripe_kit_paid").args.p_live, false);
  h = hooks();
  await core.handle(h.d, ev("r2", { item: "kit", plan: "founding" }));
  assert.equal(h.rpcs.find((x) => x.name === "stripe_kit_paid").args.p_live, true);
  h = hooks();
  await core.handle(h.d, ev("r3", { item: "renewal", member_id: "m1", rehearsal: "1" }));
  assert.equal(h.rpcs.find((x) => x.name === "stripe_renewal_paid").args.p_live, false);
});

await t("webhook: a paid kit makes the membership once, however often Stripe sends it", async () => {
  const h = hooks();
  const ev = { id: "evt_k", type: "checkout.session.completed", livemode: false, data: { object: {
    id: "cs_k", mode: "payment", payment_status: "paid", customer: "cus_9", payment_intent: "pi_9", amount_total: 9900,
    customer_details: { email: "New@X.com", name: "Sam  Jones" }, metadata: { item: "kit", plan: "founding", waiver_at: "2026-11-20T15:00:00.000Z" } } } };
  await core.handle(h.d, ev); await core.handle(h.d, ev);
  const kit = h.rpcs.filter((r) => r.name === "stripe_kit_paid");
  assert.equal(kit.length, 1);
  assert.equal(kit[0].args.p_first_name, "Sam"); assert.equal(kit[0].args.p_amount, 9900); assert.equal(kit[0].args.p_plan, "founding");
});

await t("webhook: a second kit payment for an email that already has the kit is refunded, and a failed refund is logged, not thrown", async () => {
  const mk = (id) => ({ id, type: "checkout.session.completed", livemode: true, data: { object: { id: "cs_" + id, mode: "payment", payment_status: "paid",
    customer: "cus_9", payment_intent: "pi_dup", amount_total: 9900, customer_details: { email: "a@x.com", name: "A" }, metadata: { item: "kit", plan: "founding" } } } });
  const calls = [], logs = [];
  const d = { log: (...a) => logs.push(a.join(" ")), rpc: async (name) => name === "stripe_event_claim" ? true : { member_id: "m1", duplicate: true, note: "paid for a kit again" },
    stripe: async (path, params) => { calls.push({ path, params }); return { id: "re_1" }; } };
  let r = await core.handle(d, mk("evt_d1"));
  assert.equal(r.body.refunded, true); assert.equal(calls[0].path, "refunds");
  assert.equal(calls[0].params.payment_intent, "pi_dup"); assert.equal(calls[0].params.reason, "duplicate");
  d.stripe = async () => { throw new Error("no permission"); };
  r = await core.handle(d, mk("evt_d2"));
  assert.equal(r.status, 200); assert.equal(r.body.refunded, false); assert.ok(logs.some((l) => /NOT refunded/.test(l) && /pi_dup/.test(l)));
  // a first, ordinary payment is never refunded
  const c2 = []; const d2 = { log: () => {}, rpc: async (name) => name === "stripe_event_claim" ? true : { member_id: "m2", duplicate: false }, stripe: async (p) => { c2.push(p); return {}; } };
  r = await core.handle(d2, mk("evt_d3")); assert.equal(r.body.refunded, undefined); assert.equal(c2.length, 0);
});

await t("webhook: unpaid sessions wait; renewal, subscription and full refunds go to the right function", async () => {
  const h = hooks();
  await core.handle(h.d, { id: "e1", type: "checkout.session.completed", data: { object: { mode: "payment", payment_status: "unpaid", metadata: { item: "kit" } } } });
  assert.equal(h.rpcs.filter((r) => r.name === "stripe_kit_paid").length, 0);
  await core.handle(h.d, { id: "e2", type: "checkout.session.completed", data: { object: { id: "cs_r", mode: "payment", payment_status: "paid", metadata: { item: "renewal", member_id: "m1" } } } });
  h.sub = { id: "sub_1", customer: "cus_1", status: "active", cancel_at_period_end: true,
    items: { data: [{ current_period_end: Date.parse("2026-12-20T12:00:00Z") / 1000 }] }, metadata: { member_id: "m1" } };
  // the event carries a stale snapshot (still "incomplete"); the handler reads the subscription as it is now
  await core.handle(h.d, { id: "e3", type: "customer.subscription.created", data: { object: { id: "sub_1", status: "incomplete", metadata: { member_id: "m1" } } } });
  await core.handle(h.d, { id: "e4", type: "charge.refunded", data: { object: { refunded: false, payment_intent: "pi_1" } } });
  await core.handle(h.d, { id: "e5", type: "charge.refunded", data: { object: { refunded: true, payment_intent: "pi_1" } } });
  const names = h.rpcs.map((r) => r.name).filter((n) => n !== "stripe_event_claim");
  assert.deepEqual(names, ["stripe_renewal_paid", "stripe_care_sub", "stripe_refunded"]);
  const care = h.rpcs.find((r) => r.name === "stripe_care_sub").args;
  assert.equal(care.p_end, "2026-12-20"); assert.equal(care.p_status, "active");
});

await t("emails: a paid kit gets the order confirmation once; a refunded kit gets the refund email that fits; a failed send never fails the webhook", async () => {
  const sent = [];
  const mk = (over = {}) => { const h = hooks(); h.d.email = async (kind, key, to, m) => { sent.push({ kind, key, to, m }); return true; };
    h.d.memberById = async () => ({ email: "Buyer@X.com", repo_url: "https://github.com/buyer/my-robot" }); Object.assign(h.d, over); return h; };
  const paid = (id, email, plan = "founding") => ({ id, type: "checkout.session.completed", livemode: true, created: Date.UTC(2027, 0, 5, 12) / 1000, data: { object: {
    id: "cs_" + id, mode: "payment", payment_status: "paid", customer: "cus_1", payment_intent: "pi_" + id, amount_total: 9900,
    customer_details: { email, name: "Sam Jones" }, metadata: { item: "kit", plan } } } });
  let h = mk();
  let r = await core.handle(h.d, paid("o1", "Buyer@X.com")); await core.handle(h.d, paid("o1", "Buyer@X.com"));
  assert.equal(r.body.emailed, true); assert.equal(sent.length, 1);
  assert.equal(sent[0].kind, "order"); assert.equal(sent[0].key, "o1"); assert.equal(sent[0].to, "buyer@x.com");
  assert.match(sent[0].m.subject, /founding member/); assert.match(sent[0].m.text, /5 January 2027/); assert.match(sent[0].m.text, /until 5 January 2028/);
  assert.match(sent[0].m.text, /14-day right to cancel/); assert.doesNotMatch(sent[0].m.html + sent[0].m.text, /@@/);
  sent.length = 0;
  await core.handle(mk().d, paid("o2", "s@x.com", "standard"));
  assert.doesNotMatch(sent[0].m.subject, /founding/); assert.match(sent[0].m.text, /£199\.00/);
  // the payments simulation (example.com) is never emailed; nor is a second payment that is being sent straight back
  sent.length = 0;
  r = await core.handle(mk().d, paid("o3", "paysim+1@example.com")); assert.equal(r.body.emailed, false);
  h = mk(); h.d.rpc = async (name) => name === "stripe_event_claim" ? true : { duplicate: true, member_id: "m1" };
  await core.handle(h.d, paid("o4", "dup@x.com")); assert.equal(sent.length, 0);
  // refunds: a kit with a copy on GitHub gets the steps and the link; without one, nothing to do; other items get no email
  const refund = (id) => ({ id, type: "charge.refunded", created: Date.UTC(2027, 0, 9, 12) / 1000, data: { object: { refunded: true, payment_intent: "pi_1", amount_refunded: 9900, payment_method_details: { card: { brand: "amex", last4: "4004" } } } } });
  const refunded = (item, over) => { const x = mk(over); x.d.rpc = async (name) => name === "stripe_event_claim" ? true : { known: true, item, member_id: "m1" }; return x; };
  r = await core.handle(refunded("kit").d, refund("f1"));
  assert.equal(r.body.emailed, true); assert.equal(sent[0].kind, "refund"); assert.equal(sent[0].to, "buyer@x.com");
  assert.match(sent[0].m.text, /£99\.00/); assert.match(sent[0].m.text, /9 January 2027/); assert.match(sent[0].m.text, /github\.com\/buyer\/my-robot/); assert.match(sent[0].m.text, /Delete this repository/);
  assert.match(sent[0].m.text, /Goes back to: Your American Express card ending 4004/); assert.match(sent[0].m.html, /American Express card ending 4004/);
  assert.equal(core.cardLine({ payment_method_details: { card: { brand: "newbrand", last4: "1234" } } }), "Your card ending 1234");
  assert.equal(core.cardLine({ payment_method_details: { card: { brand: "visa", last4: "12" } } }), null); assert.equal(core.cardLine({}), null);
  sent.length = 0;
  await core.handle(refunded("kit", { memberById: async () => ({ email: "b@x.com", repo_url: null }) }).d, refund("f2"));
  assert.match(sent[0].m.text, /nothing to delete/); assert.doesNotMatch(sent[0].m.text, /github\.com/);
  sent.length = 0;
  for (const item of ["kit_duplicate", "renewal"]) await core.handle(refunded(item).d, refund("f_" + item));
  assert.equal(sent.length, 0);
  // a refunded Robot Care month is not in purchases: the charge's customer finds the member, who is told nothing has ended
  const care = (over) => { const x = mk({ memberByCustomer: async (c) => c === "cus_1" ? { email: "Care@X.com", robot_care_sub_id: "sub_1" } : null, ...over }); x.d.rpc = async (name) => name === "stripe_event_claim" ? true : { known: false }; return x; };
  const careRefund = (id, customer) => { const e = refund(id); e.data.object.amount_refunded = 1000; e.data.object.customer = customer; return e; };
  r = await core.handle(care().d, careRefund("c1", "cus_1"));
  assert.equal(r.body.emailed, true); assert.equal(sent[0].kind, "care-refund"); assert.equal(sent[0].to, "care@x.com");
  assert.match(sent[0].m.subject, /Robot Care refund/); assert.match(sent[0].m.text, /£10\.00/); assert.match(sent[0].m.text, /carry on exactly as before/);
  assert.match(sent[0].m.text, /American Express card ending 4004/); assert.doesNotMatch(sent[0].m.text, /delete|licence/i);
  sent.length = 0;
  // an unknown customer, a member who never had Robot Care, and a charge with no customer get nothing
  await core.handle(care().d, careRefund("c2", "cus_other"));
  await core.handle(care({ memberByCustomer: async () => ({ email: "k@x.com", robot_care_sub_id: null }) }).d, careRefund("c3", "cus_1"));
  await core.handle(care().d, careRefund("c4", undefined));
  assert.equal(sent.length, 0);
  // a mail provider that is down is logged, and the webhook still answers 200 with the work recorded
  const logs = [];
  r = await core.handle(mk({ email: async () => { throw new Error("resend 500"); }, log: (...a) => logs.push(a.join(" ")) }).d, paid("o5", "z@x.com"));
  assert.equal(r.status, 200); assert.equal(r.body.emailed, false); assert.match(logs[0], /order email was NOT sent/);
  // and a function wired without email (the older shape) still works
  const bare = hooks(); r = await core.handle(bare.d, paid("o6", "z@x.com")); assert.equal(r.status, 200); assert.equal(r.body.emailed, false);
});

await t("email preview: the owner gets every version at their own address; nobody else can ask", async () => {
  const sent = [];
  const d = (m) => ({ now: NOW, member: async () => m, log: () => {}, email: async (kind, key, to, msg) => { sent.push({ to, subject: msg.subject, body: msg.html + msg.text }); return true; } });
  for (const m of [null, member(), member({ plan: "test" }), member({ plan: "owner", status: "refunded" })])
    assert.equal((await core.preview(d(m), { user: m && { id: "u" } })).status, 403);
  assert.equal(sent.length, 0);
  const r = await core.preview(d(member({ plan: "owner", email: "owner@x.com" })), { user: { id: "u" } });
  assert.deepEqual(r.body.sent, ["order-founding", "order-standard", "refund-with-robot", "refund-not-set-up", "refund-robot-care"]);
  assert.ok(sent.every((x) => x.to === "owner@x.com" && x.subject.startsWith("[Preview] ") && !/@@/.test(x.body)));
});

await t("form encoding nests like Stripe expects", async () => {
  const s = core.form({ mode: "payment", line_items: [{ price: "p", quantity: 1 }], metadata: { a: "b" }, skip: undefined }).toString();
  assert.equal(decodeURIComponent(s), "mode=payment&line_items[0][price]=p&line_items[0][quantity]=1&metadata[a]=b");
});

await t("payments email: each payment, refund and cancellation is recorded once and emailed to the owner with the running total", async () => {
  const sent = [], rec = [];
  let totals = { gross: 9900, payments: 1, refunded: 0, refunds: 0, test_net: 1000, test_payments: 1, kits: 1, care: 0 };
  const seen = new Set();
  const mk = (over = {}) => ({ log: () => {}, stripe: async () => ({ id: "sub_9", customer: "cus_9", status: "active", metadata: { member_id: "m9" } }),
    rpc: async (name, a) => { if (name === "stripe_event_claim") return true;
      if (name === "stripe_money") { rec.push(a); if (seen.has(a.p_ref)) return { new: false }; seen.add(a.p_ref);
        return { new: true, real: a.p_orig === "pi:pi_test" ? false : a.p_real, ...totals }; }
      return { member_id: "m9", known: true, item: "kit" }; },
    email: async (kind, key, to, m) => { sent.push({ kind, key, to, m }); return true; },
    memberById: async () => ({ email: "buyer@x.com", repo_url: null }),
    memberByCustomer: async () => ({ email: "buyer@x.com", plan: "founding", robot_care_sub_id: "sub_9" }),
    ownerEmail: async () => "owner@x.com", ...over });
  const kit = (id, live, meta = {}) => ({ id, type: "checkout.session.completed", livemode: live, created: Date.UTC(2027, 0, 5, 14, 10) / 1000, data: { object: {
    id: "cs_" + id, mode: "payment", payment_status: "paid", customer: "cus_9", payment_intent: "pi_" + id, amount_total: 9900,
    customer_details: { email: "buyer@x.com", name: "B" }, metadata: { item: "kit", plan: "founding", ...meta } } } });
  // a real sale: recorded as real, the owner gets the gold payments email with the totals; the buyer gets their own
  let r = await core.handle(mk(), kit("k1", true));
  assert.equal(r.body.told, true);
  const own = sent.filter((x) => x.kind === "money");
  assert.equal(own.length, 1); assert.equal(own[0].to, "owner@x.com"); assert.equal(own[0].key, "pi:pi_k1");
  assert.match(own[0].m.subject, /\[My Robot I\.S\.A\. · Payments\] Kit, founding price paid, £99\.00$/);
  assert.match(own[0].m.text, /Real sale/); assert.match(own[0].m.text, /Taken: £99\.00 from 1 payment/); assert.match(own[0].m.text, /Test payments, not counted: £10\.00 net, from 1 payment/);
  assert.match(own[0].m.text, /5 January 2027, 14:10 GMT/);
  assert.equal(rec[0].p_real, true); assert.equal(rec[0].p_kind, "kit");
  // the same event again records nothing new and sends nothing
  sent.length = 0; r = await core.handle(mk(), kit("k1", true)); assert.equal(sent.filter((x) => x.kind === "money").length, 0);
  // a rehearsal payment is a test, and says so in the subject
  sent.length = 0; await core.handle(mk(), kit("test", true, { rehearsal: "1" }));
  const t1 = sent.find((x) => x.kind === "money"); assert.match(t1.m.subject, /\(test\)$/); assert.match(t1.m.text, /Test payment/);
  // a refund of that test payment is a test too, whatever the event says
  sent.length = 0;
  await core.handle(mk(), { id: "e_re", type: "charge.refunded", livemode: true, data: { object: { id: "ch_1", refunded: true, payment_intent: "pi_test", amount_refunded: 9900, customer: "cus_9" } } });
  const re = sent.find((x) => x.kind === "money"); assert.match(re.m.subject, /Refund, £99\.00 \(test\)$/); assert.equal(rec.at(-1).p_amount, -9900); assert.equal(rec.at(-1).p_orig, "pi:pi_test");
  // a Robot Care cancellation carries the reason and the member's words
  sent.length = 0;
  const sub = { id: "sub_9", customer: "cus_9", status: "active", cancel_at_period_end: true, items: { data: [{ current_period_end: Date.UTC(2027, 1, 1, 12) / 1000 }] },
    metadata: { member_id: "m9" }, cancellation_details: { reason: "cancellation_requested", feedback: "too_expensive", comment: "Money is tight." } };
  await core.handle(mk({ stripe: async () => sub }), { id: "e_c1", type: "customer.subscription.updated", livemode: true, data: { object: sub } });
  const c = sent.find((x) => x.kind === "money");
  assert.match(c.m.subject, /Robot Care cancelled: Too expensive$/); assert.match(c.m.text, /In their words: Money is tight\./); assert.match(c.m.text, /Robot Care ends: 1 February 2027/);
  // ...and only once, when the subscription finally ends
  sent.length = 0;
  await core.handle(mk({ stripe: async () => ({ ...sub, status: "canceled", ended_at: Date.UTC(2027, 1, 1, 12) / 1000 }) }), { id: "e_c2", type: "customer.subscription.deleted", livemode: true, data: { object: sub } });
  assert.equal(sent.filter((x) => x.kind === "money").length, 0);
  // a Robot Care month (invoice.paid) for one of our subscriptions; an invoice that isn't ours is ignored
  sent.length = 0;
  r = await core.handle(mk(), { id: "e_in", type: "invoice.paid", livemode: true, data: { object: { id: "in_1", subscription: "sub_9", amount_paid: 1000, customer_email: "buyer@x.com", billing_reason: "subscription_cycle" } } });
  assert.equal(r.body.told, true); assert.match(sent[0].m.subject, /Robot Care, a month paid, £10\.00$/); assert.equal(rec.at(-1).p_kind, "robot_care");
  r = await core.handle(mk({ stripe: async () => ({ id: "sub_x", metadata: {} }) }), { id: "e_in2", type: "invoice.paid", livemode: true, data: { object: { id: "in_2", subscription: "sub_x", amount_paid: 500 } } });
  assert.equal(r.body.ignored, "not ours");
  // without ownerEmail wired, nothing is recorded or sent (and a broken send never fails the webhook)
  rec.length = 0; await core.handle(mk({ ownerEmail: undefined }), kit("k2", true)); assert.equal(rec.length, 0);
  r = await core.handle(mk({ email: async () => { throw new Error("resend down"); } }), kit("k3", true)); assert.equal(r.status, 200); assert.equal(r.body.told, false);
});

console.log(`\n${passed} passed`);
