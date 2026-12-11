#!/usr/bin/env node
// SamCart MCP server: a zero-dependency stdio MCP server over SamCart's Public API
// (https://developer.samcart.com). Auth: the key is read from SAMCART_API_KEY and
// sent in the `sc-api` header. If the variable is unset, no header is sent, so a
// proxy-injected network secret for api.samcart.com also works.

const BASE = "https://api.samcart.com/v1";
const KEY = process.env.SAMCART_API_KEY || "";
const PROTOCOL_VERSION = "2025-06-18";

// ---------- HTTP ----------

async function call(method, pathOrUrl, { query, body } = {}) {
  const url = pathOrUrl.startsWith("https://") ? new URL(pathOrUrl) : new URL(BASE + pathOrUrl);
  if (url.hostname !== "api.samcart.com") throw new Error(`Refusing to call non-SamCart host ${url.hostname}`);
  for (const [k, v] of Object.entries(query || {})) {
    if (v !== undefined && v !== null && v !== "") url.searchParams.set(k, String(v));
  }
  const headers = { Accept: "application/json" };
  if (KEY) headers["sc-api"] = KEY;
  if (body !== undefined) headers["Content-Type"] = "application/json";

  for (let attempt = 0; attempt < 3; attempt++) {
    const res = await fetch(url, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) });
    if (res.status === 429 && attempt < 2) {
      const wait = Math.min(Number(res.headers.get("retry-after")) || 5, 60);
      await new Promise((r) => setTimeout(r, wait * 1000));
      continue;
    }
    const text = await res.text();
    let data;
    try { data = text ? JSON.parse(text) : null; } catch { data = text; }
    if (!res.ok) {
      let hint = "";
      if (res.status === 401) hint = KEY
        ? " (SamCart rejected the API key: check it is current and not revoked)"
        : " (no API key: add SAMCART_API_KEY to the environment variables, then start a new session)";
      if (res.status === 403) hint = " (the key lacks the permission for this action, or the host is not allowed)";
      throw new Error(`SamCart ${method} ${url.pathname} -> HTTP ${res.status}${hint}: ${typeof data === "string" ? data.slice(0, 500) : JSON.stringify(data)}`);
    }
    return data;
  }
}

// Follows `pagination.next` links. Returns { data, pages, truncated }.
async function getAll(path, query, maxPages) {
  let page = await call("GET", path, { query: { limit: 100, ...query } });
  if (!page || !Array.isArray(page.data)) return { data: page, pages: 1, truncated: false };
  const data = [...page.data];
  let pages = 1;
  while (page?.pagination?.next && pages < maxPages) {
    page = await call("GET", page.pagination.next);
    data.push(...(page.data || []));
    pages++;
  }
  return { data, pages, truncated: Boolean(page?.pagination?.next) };
}

// ---------- Read paths ----------

const GET_PATTERNS = [
  /^\/(orders|customers|products|subscriptions|charges|failed-charges|refunds)$/,
  /^\/(orders|customers|products|subscriptions|charges|failed-charges|refunds)\/\d+$/,
  /^\/orders\/\d+\/(charges|customer|subscriptions)$/,
  /^\/orders\/batch-add-to-order\/[\w-]+$/,
  /^\/customers\/\d+\/(addresses|charges|orders|subscriptions)$/,
  /^\/products\/\d+\/orders$/,
  /^\/subscriptions\/\d+\/(charges|customer|history|plan)$/,
  /^\/charges\/\d+\/refunds(\/\d+)?$/,
  /^\/(funnels|upsells)\/\d+\/orders$/,
];

const cents = (n) => Math.round(Number(n) || 0);
const money = (c) => (c / 100).toFixed(2);

// ---------- Tools ----------

const id = (desc) => ({ type: "integer", description: desc });

const TOOLS = [
  {
    name: "samcart_get",
    description:
      "Read data from SamCart (read-only). `path` is one of: /orders, /customers, /products, /subscriptions, " +
      "/charges, /failed-charges, /refunds; /<resource>/{id}; /orders/{id}/charges|customer|subscriptions; " +
      "/customers/{id}/addresses|charges|orders|subscriptions; /products/{id}/orders; " +
      "/subscriptions/{id}/charges|customer|history|plan; /charges/{id}/refunds[/{refund_id}]; " +
      "/funnels/{id}/orders; /upsells/{id}/orders; /orders/batch-add-to-order/{batchId}. " +
      "List endpoints accept query filters such as created_at_min / created_at_max (ISO 8601 or YYYY-MM-DD), " +
      "test_mode, and others listed at developer.samcart.com. Money values are in cents. " +
      "Set all_pages to follow pagination (100 per page).",
    inputSchema: {
      type: "object",
      properties: {
        path: { type: "string", description: "API path, e.g. /orders or /customers/123/orders" },
        query: { type: "object", description: "Query filters, e.g. {\"created_at_min\":\"2026-12-01\"}", additionalProperties: true },
        all_pages: { type: "boolean", description: "Follow pagination and return every row (default false)." },
        max_pages: { type: "integer", description: "Page cap when all_pages is true (default 20 = 2,000 rows)." },
      },
      required: ["path"],
    },
    annotations: { title: "Read SamCart data", readOnlyHint: true, openWorldHint: true },
    async run({ path, query, all_pages, max_pages }) {
      const p = String(path || "").replace(/\/+$/, "");
      if (!GET_PATTERNS.some((re) => re.test(p))) throw new Error(`Unsupported path "${path}". See this tool's description for the allowed paths.`);
      if (all_pages) return getAll(p, query || {}, Math.max(1, Math.min(Number(max_pages) || 20, 200)));
      return call("GET", p, { query });
    },
  },
  {
    name: "samcart_sales_summary",
    description:
      "Summarize sales for a date range (read-only): order count, gross revenue, discounts, taxes, and a " +
      "breakdown by product. Live orders only unless include_test is true. Amounts returned in dollars.",
    inputSchema: {
      type: "object",
      properties: {
        from: { type: "string", description: "Start date, YYYY-MM-DD or ISO 8601 (inclusive)." },
        to: { type: "string", description: "End date, YYYY-MM-DD or ISO 8601 (inclusive)." },
        include_test: { type: "boolean", description: "Include test-mode orders (default false)." },
        max_pages: { type: "integer", description: "Page cap (default 50 = 5,000 orders)." },
      },
      required: ["from", "to"],
    },
    annotations: { title: "SamCart sales summary", readOnlyHint: true, openWorldHint: true },
    async run({ from, to, include_test, max_pages }) {
      const { data, pages, truncated } = await getAll(
        "/orders",
        { created_at_min: from, created_at_max: to },
        Math.max(1, Math.min(Number(max_pages) || 50, 200)),
      );
      const orders = (data || []).filter((o) => include_test || !o.test_mode);
      const byProduct = {};
      let total = 0, discount = 0, taxes = 0;
      const customers = new Set();
      for (const o of orders) {
        total += cents(o.total); discount += cents(o.discount); taxes += cents(o.taxes);
        customers.add(o.customer_id);
        for (const item of o.cart_items || []) {
          const key = item.product_name || `product ${item.product_id}`;
          const row = (byProduct[key] ||= { product_id: item.product_id, units: 0, revenue_cents: 0 });
          row.units += Number(item.quantity) || 1;
          row.revenue_cents += cents(item.initial_price?.total);
        }
      }
      const products = Object.entries(byProduct)
        .map(([name, r]) => ({ product: name, product_id: r.product_id, units: r.units, revenue: money(r.revenue_cents) }))
        .sort((a, b) => Number(b.revenue) - Number(a.revenue));
      return {
        range: { from, to }, orders: orders.length, unique_customers: customers.size,
        gross_revenue: money(total), discounts: money(discount), taxes: money(taxes),
        currency_note: "Amounts in the orders' own currency (usually USD). Refunds are not subtracted; see /refunds.",
        products, pages_read: pages,
        truncated: truncated ? "More orders exist beyond max_pages; raise it for a complete total." : false,
      };
    },
  },
  {
    name: "samcart_refund_charge",
    description: "WRITE: refund a charge (real money back to the customer). Omit amount_cents for a full refund. Confirm with the user first.",
    inputSchema: {
      type: "object",
      properties: { charge_id: id("SamCart charge ID"), amount_cents: id("Partial refund amount in cents; omit for full refund") },
      required: ["charge_id"],
    },
    annotations: { title: "Refund a charge", readOnlyHint: false, destructiveHint: true, openWorldHint: true },
    run: ({ charge_id, amount_cents }) =>
      call("POST", `/refunds/charges/${Number(charge_id)}/`, { body: amount_cents ? { amount: Number(amount_cents) } : {} }),
  },
  {
    name: "samcart_cancel_subscription",
    description: "WRITE: cancel a subscription now (active, delinquent or paused only). silent=true skips the customer email. Confirm with the user first.",
    inputSchema: {
      type: "object",
      properties: { subscription_id: id("SamCart subscription ID"), silent: { type: "boolean", description: "Do not notify the customer" } },
      required: ["subscription_id"],
    },
    annotations: { title: "Cancel a subscription", readOnlyHint: false, destructiveHint: true, openWorldHint: true },
    run: ({ subscription_id, silent }) =>
      call("POST", `/subscriptions/${Number(subscription_id)}/cancel`, { body: silent ? { silent_cancel: true } : {} }),
  },
  {
    name: "samcart_schedule_cancel_subscription",
    description: "WRITE: schedule a subscription to cancel at the end of the billing period (cancel_when=end) or on a date (cancel_when=custom + schedule_date YYYY-MM-DD). Confirm with the user first.",
    inputSchema: {
      type: "object",
      properties: {
        subscription_id: id("SamCart subscription ID"),
        cancel_when: { type: "string", enum: ["end", "custom"] },
        schedule_date: { type: "string", description: "YYYY-MM-DD; required when cancel_when is custom" },
      },
      required: ["subscription_id", "cancel_when"],
    },
    annotations: { title: "Schedule a cancellation", readOnlyHint: false, destructiveHint: true, openWorldHint: true },
    run: ({ subscription_id, cancel_when, schedule_date }) =>
      call("POST", `/subscriptions/${Number(subscription_id)}/scheduleCancel`, {
        body: cancel_when === "custom" ? { cancel_when, schedule_date } : { cancel_when },
      }),
  },
  {
    name: "samcart_update_subscription",
    description: "WRITE: change a subscription's next rebilling date (ISO 8601, future, active or delinquent subscriptions). Confirm with the user first.",
    inputSchema: {
      type: "object",
      properties: { subscription_id: id("SamCart subscription ID"), next_rebilling_date: { type: "string", description: "e.g. 2027-01-15T00:00:00Z" } },
      required: ["subscription_id", "next_rebilling_date"],
    },
    annotations: { title: "Update a subscription", readOnlyHint: false, destructiveHint: true, openWorldHint: true },
    run: ({ subscription_id, next_rebilling_date }) =>
      call("POST", `/subscriptions/${Number(subscription_id)}/update`, { body: { next_rebilling_date } }),
  },
  {
    name: "samcart_update_order_custom_field",
    description: "WRITE: set a custom field on an order. Find the slug in the order's custom_fields object.",
    inputSchema: {
      type: "object",
      properties: { order_id: id("SamCart order ID"), custom_field_slug: { type: "string" }, custom_field_data: { type: "string" } },
      required: ["order_id", "custom_field_slug", "custom_field_data"],
    },
    annotations: { title: "Update an order custom field", readOnlyHint: false, destructiveHint: false, idempotentHint: true, openWorldHint: true },
    run: ({ order_id, custom_field_slug, custom_field_data }) =>
      call("PUT", `/orders/${Number(order_id)}`, { body: { custom_field_slug, custom_field_data } }),
  },
  {
    name: "samcart_add_to_order",
    description: "WRITE: charge a product to an existing order's saved payment method (the customer is charged immediately). Confirm with the user first.",
    inputSchema: {
      type: "object",
      properties: { order_id: id("SamCart order ID"), product_id: id("Product to charge") },
      required: ["order_id", "product_id"],
    },
    annotations: { title: "Charge a product to an order", readOnlyHint: false, destructiveHint: true, openWorldHint: true },
    run: ({ order_id, product_id }) =>
      call("POST", `/orders/${Number(order_id)}/add-to-order`, { body: { product_id: Number(product_id) } }),
  },
  {
    name: "samcart_batch_add_to_order",
    description: "WRITE: charge every listed product to every listed order (up to 5,000 orders x 25 products), asynchronously. Returns a batch_id; check it with samcart_get /orders/batch-add-to-order/{batchId}. Confirm with the user first.",
    inputSchema: {
      type: "object",
      properties: {
        order_ids: { type: "array", items: { type: "integer" } },
        product_ids: { type: "array", items: { type: "integer" } },
      },
      required: ["order_ids", "product_ids"],
    },
    annotations: { title: "Batch charge products to orders", readOnlyHint: false, destructiveHint: true, openWorldHint: true },
    run: ({ order_ids, product_ids }) =>
      call("POST", "/orders/batch-add-to-order", { body: { order_ids: order_ids.map(Number), product_ids: product_ids.map(Number) } }),
  },
];

// ---------- MCP stdio (newline-delimited JSON-RPC) ----------

const send = (msg) => process.stdout.write(JSON.stringify(msg) + "\n");

async function handle(msg) {
  const { id: rid, method, params } = msg;
  if (rid === undefined) return; // notification
  try {
    if (method === "initialize") {
      return send({ jsonrpc: "2.0", id: rid, result: {
        protocolVersion: params?.protocolVersion || PROTOCOL_VERSION,
        capabilities: { tools: {} },
        serverInfo: { name: "samcart", version: "1.0.0" },
        instructions: "SamCart store data and actions. Money is in cents in raw API data. Every WRITE tool changes real customer billing: confirm the exact change with the user before calling it.",
      } });
    }
    if (method === "ping") return send({ jsonrpc: "2.0", id: rid, result: {} });
    if (method === "tools/list") {
      return send({ jsonrpc: "2.0", id: rid, result: {
        tools: TOOLS.map(({ name, description, inputSchema, annotations }) => ({ name, description, inputSchema, annotations })),
      } });
    }
    if (method === "tools/call") {
      const tool = TOOLS.find((t) => t.name === params?.name);
      if (!tool) throw Object.assign(new Error(`Unknown tool ${params?.name}`), { code: -32602 });
      try {
        const out = await tool.run(params.arguments || {});
        return send({ jsonrpc: "2.0", id: rid, result: { content: [{ type: "text", text: JSON.stringify(out, null, 1) }] } });
      } catch (e) {
        return send({ jsonrpc: "2.0", id: rid, result: { isError: true, content: [{ type: "text", text: String(e.message || e) }] } });
      }
    }
    send({ jsonrpc: "2.0", id: rid, error: { code: -32601, message: `Method not found: ${method}` } });
  } catch (e) {
    send({ jsonrpc: "2.0", id: rid, error: { code: e.code || -32603, message: String(e.message || e) } });
  }
}

let buf = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (chunk) => {
  buf += chunk;
  let nl;
  while ((nl = buf.indexOf("\n")) >= 0) {
    const line = buf.slice(0, nl).trim();
    buf = buf.slice(nl + 1);
    if (!line) continue;
    let msg;
    try { msg = JSON.parse(line); } catch { send({ jsonrpc: "2.0", id: null, error: { code: -32700, message: "Parse error" } }); continue; }
    handle(msg);
  }
});
