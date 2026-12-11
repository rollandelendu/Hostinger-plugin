#!/usr/bin/env node
// Skool bot: adds each new buyer of "12 Months of Group Coaching with Rolland"
// (SamCart product 1145421) to Rolland's Skool group by email invite.
//
//   node skool-bot/add-buyers.mjs            dry run: finds new buyers, logs in,
//                                            checks Members, fills the invite form
//                                            but never presses SEND INVITE
//   node skool-bot/add-buyers.mjs --live     really sends the invites
//   --order <id>                             only this SamCart order, even if it
//                                            is already in the processed log
//   --form-test                              dry run only: skip the Members check
//                                            so the invite form gets filled (test)
//
// Rules (from Rolland, Dec 2026): human-paced, only opens Skool when there is a
// new buyer, at most MAX_INVITES per run, and on any failure it stops and
// alerts (exit code 2, a line starting "ALERT:") instead of retrying.
//
// Needs env vars SKOOL_EMAIL, SKOOL_PASSWORD, SAMCART_API_KEY. Never prints them.
// The last line of output is a JSON summary for the scheduled task to read.

import { createRequire } from "node:module";
import { readFileSync, writeFileSync, mkdirSync, existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const HERE = dirname(fileURLToPath(import.meta.url));
const LOG_PATH = join(HERE, "processed.json");
const SHOT_DIR = process.env.SKOOL_BOT_SHOTS || join(HERE, "..", ".skool-bot-shots"); // gitignored
const PRODUCT_ID = 1145421;
const GROUP = "https://www.skool.com/tr-mavericks-4803";
const MAX_INVITES = 3;
const UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36";

const args = process.argv.slice(2);
const LIVE = args.includes("--live");
const FORM_TEST = args.includes("--form-test");
if (FORM_TEST && LIVE) { console.log("ALERT: --form-test cannot be combined with --live"); process.exit(2); }
const ONLY_ORDER = args.includes("--order") ? Number(args[args.indexOf("--order") + 1]) : null;

const summary = { mode: LIVE ? "live" : "dry-run", invited: [], already_member: [], would_invite: [], skipped: [], error: null };
const pause = (min, max) => new Promise((r) => setTimeout(r, min + Math.random() * (max - min)));
const log = (...m) => console.log(new Date().toISOString().slice(11, 19), ...m);

// ---------- processed log (no emails stored: order, customer id, name, outcome) ----------

function loadLog() {
  return existsSync(LOG_PATH) ? JSON.parse(readFileSync(LOG_PATH, "utf8")) : { orders: {} };
}
function saveLog(db) {
  writeFileSync(LOG_PATH, JSON.stringify(db, null, 2) + "\n");
}

// ---------- SamCart ----------

async function samcart(path) {
  const key = process.env.SAMCART_API_KEY || "";
  const url = path.startsWith("https://") ? path : "https://api.samcart.com/v1" + path;
  if (new URL(url).hostname !== "api.samcart.com") throw new Error("refusing non-SamCart host");
  const res = await fetch(url, { headers: { Accept: "application/json", ...(key ? { "sc-api": key } : {}) } });
  if (!res.ok) throw new Error(`SamCart ${new URL(url).pathname} -> HTTP ${res.status}`);
  return res.json();
}

async function coachingBuyers() {
  const orders = [];
  let page = await samcart(`/products/${PRODUCT_ID}/orders?limit=100`);
  for (let i = 0; ; i++) {
    orders.push(...(page.data || []));
    if (!page.pagination?.next || i > 20) break;
    page = await samcart(page.pagination.next);
  }
  // Live orders where the coaching line item was actually charged (not refunded/failed).
  return orders.filter((o) => !o.test_mode && (o.cart_items || []).some(
    (c) => c.product_id === PRODUCT_ID && c.status === "charged"));
}

// ---------- Skool ----------

async function login(page) {
  await page.goto("https://www.skool.com/login", { waitUntil: "domcontentloaded", timeout: 60000 });
  await pause(2500, 4000);
  await page.locator("input[type=email], input[name=email]").first().pressSequentially(process.env.SKOOL_EMAIL, { delay: 60 + Math.random() * 60 });
  await pause(500, 1200);
  await page.locator("input[type=password]").first().pressSequentially(process.env.SKOOL_PASSWORD, { delay: 60 + Math.random() * 60 });
  await pause(600, 1400);
  await page.locator("button[type=submit]").first().click();
  await page.waitForURL((u) => !u.pathname.startsWith("/login"), { timeout: 30000 })
    .catch(() => { throw new Error("Skool login failed (still on the login page: wrong password, a new login check, or a captcha)"); });
  await pause(2000, 3500);
}

async function openMembers(page) {
  await page.goto(`${GROUP}/-/members`, { waitUntil: "domcontentloaded", timeout: 60000 });
  await pause(3000, 4500);
  if (!(await page.locator("button").filter({ hasText: /^invite$/i }).count()))
    throw new Error("Members page has no INVITE button (not logged in as owner, or Skool changed the page)");
  // The list loads after the page shell; the owner row is always in it.
  await page.getByText("(Owner)").first().waitFor({ timeout: 20000 })
    .catch(() => { throw new Error("Members list did not load"); });
  await pause(800, 1500);
}

// Searches the Members list by name. Returns true if an active member matches.
// Leaves the page on the Members tab either way.
const norm = (t) => t.toLowerCase().replace(/\s+/g, " "); // Skool uses non-breaking spaces
async function isMember(page, first, last) {
  const want = norm(`${first} ${last.trim().split(/\s+/).pop()}`); // "Braddock M Krahn" -> "braddock krahn"
  if (norm(await page.innerText("body")).includes(want)) return true;
  // Long lists only show the first page; use the header's member search.
  const box = page.locator('input[placeholder="Search members"]').filter({ visible: true }).first();
  await box.click();
  await box.pressSequentially(first, { delay: 80 });
  await page.keyboard.press("Enter");
  await pause(3000, 4500);
  const found = norm(await page.innerText("body")).includes(want);
  await openMembers(page);
  return found;
}

async function invite(page, email, label) {
  await page.locator("button").filter({ hasText: /^invite$/i }).first().click();
  await pause(1500, 2500);
  await page.getByText("Invite people via email or CSV").click();
  await pause(1000, 2000);
  // The email box has no placeholder (its "Email address" text is a floating
  // label), so take the input right before the SEND INVITE button.
  const send = page.locator("button").filter({ hasText: /^send invite$/i }).first();
  if (!(await send.count())) throw new Error("Invite form has no SEND INVITE button (Skool changed the page)");
  const field = send.locator("xpath=preceding::input[1]");
  if (!(await field.count()) || (await field.getAttribute("readonly")) !== null)
    throw new Error("Invite form has no email field (Skool changed the page)");
  await field.click();
  await field.pressSequentially(email, { delay: 70 + Math.random() * 60 });
  await pause(1000, 2000);
  if (!LIVE) {
    await page.screenshot({ path: join(SHOT_DIR, `dry-run-${label}.png`) });
    log(`dry run: form filled for ${label}, SEND INVITE not pressed`);
    return;
  }
  await send.click();
  await pause(3000, 4500);
  await page.screenshot({ path: join(SHOT_DIR, `sent-${label}.png`) });
  const text = (await page.innerText("body")).toLowerCase();
  if (/error|invalid|failed|something went wrong/.test(text) && !/success|sent|invited/.test(text))
    throw new Error(`Skool showed an error after SEND INVITE for ${label} (see sent-${label}.png)`);
  if ((await field.inputValue().catch(() => "")) === email && !/success|sent|invited/.test(text))
    throw new Error(`No sign the invite for ${label} went through (field still filled, no confirmation)`);
}

// ---------- main ----------

async function main() {
  for (const v of ["SKOOL_EMAIL", "SKOOL_PASSWORD"])
    if (!process.env[v]) throw new Error(`${v} is not set`);
  mkdirSync(SHOT_DIR, { recursive: true });

  const db = loadLog();
  let todo = (await coachingBuyers()).filter((o) => ONLY_ORDER ? o.id === ONLY_ORDER : !db.orders[o.id]);
  todo.sort((a, b) => a.order_date.localeCompare(b.order_date));
  if (!todo.length) { log("no new coaching buyers"); return; }
  if (todo.length > MAX_INVITES) {
    summary.skipped = todo.slice(MAX_INVITES).map((o) => o.id);
    todo = todo.slice(0, MAX_INVITES);
    log(`more than ${MAX_INVITES} new buyers; the rest wait for the next run`);
  }

  const buyers = [];
  for (const o of todo) {
    const r = await samcart(`/customers/${o.customer_id}`); const c = r.data || r;
    if (!c.email) throw new Error(`SamCart customer ${o.customer_id} (order ${o.id}) has no email`);
    buyers.push({ order: o.id, customer: o.customer_id, date: o.order_date, first: c.first_name || "", last: c.last_name || "", email: c.email });
  }
  log(`${buyers.length} new buyer(s): ${buyers.map((b) => `${b.first} ${b.last} (order ${b.order})`).join(", ")}`);

  const browser = await chromium.launch();
  const page = await (await browser.newContext({ viewport: { width: 1280, height: 900 }, userAgent: UA })).newPage();
  let current = null;
  try {
    await login(page);
    log("logged in");
    for (const b of buyers) {
      current = b;
      const label = `order-${b.order}`;
      const name = `${b.first} ${b.last}`.trim();
      await openMembers(page);
      const record = { customer: b.customer, name, order_date: b.date, at: new Date().toISOString() };
      if (!FORM_TEST && await isMember(page, b.first, b.last)) {
        log(`${name} is already a member; not inviting`);
        summary.already_member.push({ order: b.order, name });
        if (LIVE) db.orders[b.order] = { ...record, outcome: "already_member" };
      } else {
        await invite(page, b.email, label);
        if (LIVE) {
          log(`invited ${name}`);
          summary.invited.push({ order: b.order, name });
          db.orders[b.order] = { ...record, outcome: "invited" };
        } else summary.would_invite.push({ order: b.order, name });
      }
      if (LIVE) saveLog(db); // save after each buyer so a later failure never re-invites
      await pause(4000, 9000);
    }
  } catch (e) {
    await page.screenshot({ path: join(SHOT_DIR, "failure.png") }).catch(() => {});
    e.message = (current ? `while handling order ${current.order}: ` : "") + e.message;
    throw e;
  } finally {
    await browser.close();
  }
}

main()
  .then(() => console.log(JSON.stringify(summary)))
  .catch((e) => {
    const msg = String(e.message).split("\n")[0]; // drop Playwright's call log
    summary.error = msg;
    console.log(`ALERT: Skool bot stopped: ${msg}`);
    console.log(JSON.stringify(summary));
    process.exit(2);
  });
