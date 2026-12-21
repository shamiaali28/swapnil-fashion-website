// Swapnil Fashion catalogue editor API (Cloudflare Worker).
//
// The /admin page calls this. It checks the owner's password, then saves each
// change as one commit to data/catalogue.json (+ photo) in the GitHub repo.
// GitHub Actions rebuilds and publishes the site after every commit.
//
// Secrets (wrangler secret put …): GITHUB_TOKEN, ADMIN_PASSWORD, SESSION_SECRET
// Vars (wrangler.toml): GITHUB_REPO, BRANCH, ALLOWED_ORIGINS

const GH = "https://api.github.com";
const CATALOGUE = "data/catalogue.json";
const PHOTOS = "src/photos/";
// photos the site itself uses (hero, showroom): never delete these
const PROTECTED = new Set(["122137347339281732_og.jpg", "profile.jpg"]);
const SESSION_DAYS = 30;
const MAX_PHOTO_BYTES = 8 * 1024 * 1024;

class HttpError extends Error {
  constructor(status, message) { super(message); this.status = status; }
}

export default {
  async fetch(req, env) {
    const origin = req.headers.get("Origin") || "";
    const allowed = (env.ALLOWED_ORIGINS || "").split(",").map((s) => s.trim()).filter(Boolean);
    const cors = {
      "Access-Control-Allow-Origin": allowed.includes(origin) ? origin : allowed[0] || "",
      "Access-Control-Allow-Methods": "GET,POST,OPTIONS",
      "Access-Control-Allow-Headers": "Content-Type,Authorization",
      "Access-Control-Max-Age": "86400",
      "Vary": "Origin",
    };
    if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: cors });

    let res;
    try {
      const url = new URL(req.url);
      if (url.pathname === "/login" && req.method === "POST") res = await login(req, env);
      else {
        if (!(await authed(req, env))) throw new HttpError(401, "আবার লগ ইন করুন");
        if (url.pathname === "/catalogue" && req.method === "GET") res = json({ catalogue: (await readCatalogue(env, env.BRANCH)).data });
        else if (url.pathname === "/save" && req.method === "POST") res = await save(req, env);
        else if (url.pathname === "/status" && req.method === "GET") res = await status(url, env);
        else throw new HttpError(404, "Not found");
      }
    } catch (e) {
      const status = e instanceof HttpError ? e.status : 500;
      if (status === 500) console.error(e && e.stack || e);
      res = json({ message: status === 500 ? "সার্ভারে সমস্যা হয়েছে। একটু পরে আবার চেষ্টা করুন।" : e.message }, status);
    }
    for (const [k, v] of Object.entries(cors)) res.headers.set(k, v);
    return res;
  },
};

function json(data, status = 200) {
  return new Response(JSON.stringify(data), { status, headers: { "Content-Type": "application/json; charset=utf-8" } });
}

// ---------- auth ----------
const enc = new TextEncoder();
const b64url = (buf) => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
const fromB64url = (s) => Uint8Array.from(atob(s.replace(/-/g, "+").replace(/_/g, "/")), (c) => c.charCodeAt(0));

async function hmacKey(env) {
  return crypto.subtle.importKey("raw", enc.encode(env.SESSION_SECRET), { name: "HMAC", hash: "SHA-256" }, false, ["sign", "verify"]);
}

async function login(req, env) {
  const body = await req.json().catch(() => ({}));
  const given = typeof body.password === "string" ? body.password : "";
  const [a, b] = await Promise.all([given, env.ADMIN_PASSWORD].map((s) => crypto.subtle.digest("SHA-256", enc.encode(s))));
  if (!crypto.subtle.timingSafeEqual(a, b)) {
    await new Promise((r) => setTimeout(r, 800)); // slow down guessing
    throw new HttpError(403, "পাসওয়ার্ড ভুল");
  }
  const exp = Math.floor(Date.now() / 1000) + SESSION_DAYS * 86400;
  const sig = await crypto.subtle.sign("HMAC", await hmacKey(env), enc.encode("v1." + exp));
  return json({ token: `${exp}.${b64url(sig)}` });
}

async function authed(req, env) {
  const m = /^Bearer (\d+)\.([\w-]+)$/.exec(req.headers.get("Authorization") || "");
  if (!m || Number(m[1]) < Date.now() / 1000) return false;
  try {
    return await crypto.subtle.verify("HMAC", await hmacKey(env), fromB64url(m[2]), enc.encode("v1." + m[1]));
  } catch { return false; }
}

// ---------- GitHub ----------
async function gh(env, path, opts = {}) {
  const r = await fetch(GH + `/repos/${env.GITHUB_REPO}` + path, {
    ...opts,
    headers: {
      "Authorization": `Bearer ${env.GITHUB_TOKEN}`,
      "Accept": "application/vnd.github+json",
      "X-GitHub-Api-Version": "2022-11-28",
      "User-Agent": "swapnil-fashion-admin",
      ...(opts.body ? { "Content-Type": "application/json" } : {}),
    },
  });
  if (!r.ok) {
    const err = new Error(`GitHub ${r.status} ${path}: ${(await r.text()).slice(0, 300)}`);
    err.ghStatus = r.status;
    throw err;
  }
  return r.json();
}

const utf8ToB64 = (s) => {
  const bytes = enc.encode(s);
  let bin = "";
  for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(bin);
};
const b64ToUtf8 = (b64) => new TextDecoder().decode(Uint8Array.from(atob(b64.replace(/\s/g, "")), (c) => c.charCodeAt(0)));

async function readCatalogue(env, ref) {
  const f = await gh(env, `/contents/${CATALOGUE}?ref=${encodeURIComponent(ref)}`);
  return { data: JSON.parse(b64ToUtf8(f.content)) };
}

// ---------- validation ----------
const str = (v, max, field, required = false) => {
  const s = typeof v === "string" ? v.trim() : "";
  if (required && !s) throw new HttpError(400, `${field} লিখুন`);
  if (s.length > max) throw new HttpError(400, `${field} অনেক লম্বা`);
  return s;
};

function photoFrom(b64) {
  if (typeof b64 !== "string" || !b64) return null;
  let bytes;
  try { bytes = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0)); } catch { throw new HttpError(400, "ছবিটি ঠিকমতো আসেনি। আবার চেষ্টা করুন।"); }
  if (bytes.length > MAX_PHOTO_BYTES) throw new HttpError(400, "ছবিটি অনেক বড়");
  const isJpeg = bytes[0] === 0xff && bytes[1] === 0xd8;
  const isPng = bytes[0] === 0x89 && bytes[1] === 0x50;
  const isWebp = bytes[8] === 0x57 && bytes[9] === 0x45 && bytes[10] === 0x42 && bytes[11] === 0x50;
  if (!isJpeg && !isPng && !isWebp) throw new HttpError(400, "এটা ছবির ফাইল নয়");
  return { b64, ext: isJpeg ? "jpg" : isPng ? "png" : "webp" };
}

const newId = (prefix) => prefix + Date.now().toString(36) + Math.random().toString(36).slice(2, 5);

// Apply one change. Returns the files to write/delete and a commit message.
function apply(cat, body) {
  const files = [];
  const unusedPhoto = (name, exceptId) =>
    name && !PROTECTED.has(name) && !cat.products.some((p) => p.id !== exceptId && p.photo === name);
  const find = (id) => {
    const p = cat.products.find((x) => x.id === id);
    if (!p) throw new HttpError(404, "এই পোশাকটি আর নেই। পেজটি রিফ্রেশ করুন।");
    return p;
  };

  switch (body.op) {
    case "upsert": {
      const i = body.product || {};
      const existing = i.id ? find(i.id) : null;
      const catId = String(i.cat || "");
      if (!cat.categories.some((c) => c.id === catId)) throw new HttpError(400, "ধরন বাছুন");
      let price = null;
      if (i.price !== null && i.price !== undefined && i.price !== "") {
        price = Number(i.price);
        if (!Number.isInteger(price) || price < 0 || price > 100000000) throw new HttpError(400, "দাম ঠিক নেই");
      }
      const photo = photoFrom(body.photo);
      if (!existing && !photo) throw new HttpError(400, "একটি ছবি দিন");
      const p = existing || { id: newId("p"), added: new Date().toISOString(), post: "" };
      Object.assign(p, {
        cat: catId,
        bn: str(i.bn, 100, "নাম", true),
        en: str(i.en, 100, "ইংরেজি নাম"),
        desc_bn: str(i.desc_bn, 300, "বর্ণনা"),
        desc_en: str(i.desc_en, 300, "ইংরেজি বর্ণনা"),
        price, offer: !!i.offer && price !== null, sold: !!i.sold,
      });
      if (photo) {
        const old = existing && existing.photo;
        const name = `${p.id}-${Date.now().toString(36)}.${photo.ext}`;
        files.push({ path: PHOTOS + name, b64: photo.b64 });
        p.photo = name;
        p.crop = null; // new photo: centre crop to 3:4
        if (old && unusedPhoto(old, p.id)) files.push({ path: PHOTOS + old, remove: true });
      }
      if (!existing) cat.products.push(p);
      return { files, id: p.id, message: `${existing ? "Edit" : "Add"} product: ${p.en || p.bn}` };
    }
    case "sold": {
      const p = find(body.id);
      p.sold = !!body.sold;
      return { files, id: p.id, message: `Mark ${p.sold ? "sold" : "available"}: ${p.en || p.bn}` };
    }
    case "delete": {
      const p = find(body.id);
      cat.products = cat.products.filter((x) => x.id !== p.id);
      if (unusedPhoto(p.photo, p.id)) files.push({ path: PHOTOS + p.photo, remove: true });
      return { files, message: `Delete product: ${p.en || p.bn}` };
    }
    case "category": {
      const i = body.category || {};
      const c = i.id ? cat.categories.find((x) => x.id === i.id) : null;
      if (i.id && !c) throw new HttpError(404, "এই ধরনটি আর নেই");
      const bn = str(i.bn, 60, "ধরনের নাম", true), en = str(i.en, 60, "ইংরেজি নাম");
      if (c) Object.assign(c, { bn, en });
      else cat.categories.push({ id: newId("c"), bn, en });
      return { files, message: `${c ? "Rename" : "Add"} category: ${en || bn}` };
    }
    case "category_delete": {
      if (cat.products.some((p) => p.cat === body.id)) throw new HttpError(400, "এই ধরনে পোশাক আছে, আগে সেগুলো সরান");
      if (cat.categories.length <= 1) throw new HttpError(400, "অন্তত একটি ধরন রাখতে হবে");
      const before = cat.categories.length;
      cat.categories = cat.categories.filter((c) => c.id !== body.id);
      if (cat.categories.length === before) throw new HttpError(404, "এই ধরনটি আর নেই");
      return { files, message: "Delete category" };
    }
    default:
      throw new HttpError(400, "Unknown action");
  }
}

// One commit per change. Retries if someone else committed in between.
async function save(req, env) {
  const body = await req.json().catch(() => null);
  if (!body || typeof body !== "object") throw new HttpError(400, "Bad request");

  for (let attempt = 0; attempt < 3; attempt++) {
    const ref = await gh(env, `/git/ref/heads/${env.BRANCH}`);
    const parent = ref.object.sha;
    const parentCommit = await gh(env, `/git/commits/${parent}`);
    const { data: cat } = await readCatalogue(env, parent);

    const result = apply(cat, structuredClone(body));
    const tree = [];
    for (const f of result.files) {
      if (f.remove) { tree.push({ path: f.path, mode: "100644", type: "blob", sha: null }); continue; }
      const blob = await gh(env, "/git/blobs", { method: "POST", body: JSON.stringify({ content: f.b64, encoding: "base64" }) });
      tree.push({ path: f.path, mode: "100644", type: "blob", sha: blob.sha });
    }
    const catBlob = await gh(env, "/git/blobs", {
      method: "POST", body: JSON.stringify({ content: utf8ToB64(JSON.stringify(cat, null, 1) + "\n"), encoding: "base64" }),
    });
    tree.push({ path: CATALOGUE, mode: "100644", type: "blob", sha: catBlob.sha });

    const newTree = await gh(env, "/git/trees", { method: "POST", body: JSON.stringify({ base_tree: parentCommit.tree.sha, tree }) });
    const commit = await gh(env, "/git/commits", {
      method: "POST",
      body: JSON.stringify({
        message: `Admin: ${result.message}`,
        tree: newTree.sha, parents: [parent],
        author: { name: "Swapnil Fashion admin", email: "admin@swapnilfashion.sitesake.co.uk", date: new Date().toISOString() },
      }),
    });
    try {
      await gh(env, `/git/refs/heads/${env.BRANCH}`, { method: "PATCH", body: JSON.stringify({ sha: commit.sha, force: false }) });
    } catch (e) {
      if (e.ghStatus === 422 && attempt < 2) continue; // branch moved, try again on top
      throw e;
    }
    return json({ ok: true, commit: commit.sha, id: result.id || null, catalogue: cat });
  }
  throw new HttpError(409, "একসাথে অনেক পরিবর্তন হচ্ছে। আবার চেষ্টা করুন।");
}

// Has the website finished rebuilding after this commit?
async function status(url, env) {
  const sha = url.searchParams.get("sha") || "";
  if (!/^[0-9a-f]{40}$/.test(sha)) throw new HttpError(400, "Bad sha");
  const runs = await gh(env, `/actions/runs?head_sha=${sha}&per_page=10`);
  const run = (runs.workflow_runs || []).find((r) => r.path === ".github/workflows/publish.yml");
  if (!run) return json({ state: "pending" });
  if (run.status !== "completed") return json({ state: "building" });
  return json({ state: run.conclusion === "success" ? "live" : run.conclusion === "cancelled" ? "replaced" : "failed" });
}
