// listings-api.js: every call to the listing endpoints lives here.
// USE_MOCK = true fakes the backend in the browser. When the backend is merged, set it to false.
// ASSUMPTIONS to confirm with the backend teammate are marked "CONFIRM".
import { API_BASE } from "./auth.js";

export const USE_MOCK = false; // real backend (set to true to use fake data in the browser)
export const MAX_PHOTOS = 10;
export const MAX_PHOTO_MB = 5; // CONFIRM: backend photo size limit

async function req(method, path, body) {
  if (USE_MOCK) return mock(method, path, body);
  const headers = { Authorization: "Bearer " + sessionStorage.getItem("token") }; // CONFIRM: how the token is sent
  const opts = { method, headers };
  if (body instanceof FormData) opts.body = body;
  else if (body) { headers["Content-Type"] = "application/json"; opts.body = JSON.stringify(body); }
  let res;
  try { res = await fetch(API_BASE + path, opts); } catch { throw new Error("Could not reach the server. Try again later."); }
  if (res.status === 401) { sessionStorage.removeItem("token"); location.href = "login.html"; }
  if (res.status === 204) return null;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Something went wrong. Please check your information and try again.");
  return data;
}

export const getListings = (search = "", course = "") => req("GET", `/listings?search=${encodeURIComponent(search)}&course=${encodeURIComponent(course)}`);
export const getMyListings = () => req("GET", "/listings/mine");
export const getListing = (id) => req("GET", `/listings/${id}`);
export function createListing(data, files) { // one multipart request: "data" = JSON string, "photos" = 1 to 10 JPEG/PNG files
  const form = new FormData();
  form.append("data", JSON.stringify(data)); // { title, description, price, course? }  CONFIRM the field names inside data
  files.forEach((f) => form.append("photos", f));
  return req("POST", "/listings", form);
}
export const updateListing = (id, data) => req("PATCH", `/listings/${id}`, data); // to mark sold, send { is_sold: true } (CONFIRM)
export const deleteListing = (id) => req("DELETE", `/listings/${id}`);
export const deletePhoto = (id, photoId) => req("DELETE", `/listings/${id}/photos/${photoId}`);
export const getMe = () => req("GET", "/auth/me"); // the logged-in user; we use its id to check ownership
export function replacePhoto(id, photoId, file) { // PUT multipart with one file in the field "file"
  const form = new FormData();
  form.append("file", file);
  return req("PUT", `/listings/${id}/photos/${photoId}`, form);
}
export function addPhotos(id, files) { // multipart field "photos" (several files allowed)
  const form = new FormData();
  files.forEach((f) => form.append("photos", f));
  return req("POST", `/listings/${id}/photos`, form);
}

// Shows a photo in an <img>. Real photos need the login token, so we fetch them as a blob.
export async function loadPhoto(img, photoUrl) {
  try {
    if (photoUrl.startsWith("data:")) { img.src = photoUrl; return; } // mock photos
    const url = photoUrl.startsWith("http") ? photoUrl : API_BASE + photoUrl; // CONFIRM: photo_url may be a path or a full URL
    const res = await fetch(url, { cache: "no-store", headers: { Authorization: "Bearer " + sessionStorage.getItem("token") } });
    if (res.ok) img.src = URL.createObjectURL(await res.blob());
  } catch { /* leave the image blank */ }
}

// ---------------- MOCK (delete once the real backend is connected) ----------------
const KEY = "mock_listings_v3", ME = 1; // ME = the mock logged-in user's id
const seed = () => ({ next: 10, items: [
  { id: 1, seller_id: 2, title: "Calculus: Early Transcendentals", description: "8th edition, light highlighting.", price: "45.00", course: "MATH 151", is_sold: false, photos: [], created_at: "2026-11-20T12:00:00Z" },
  { id: 2, seller_id: 2, title: "TI-84 Plus calculator", description: "Works great, includes cover.", price: "40.00", course: "MATH 151", is_sold: false, photos: [], created_at: "2026-11-21T12:00:00Z" },
  { id: 3, seller_id: ME, title: "Intro to Networking textbook", description: "Like new.", price: "30.00", course: "CIS 210", is_sold: false, photos: [], created_at: "2026-11-22T12:00:00Z" },
] });
const mockDb = () => JSON.parse(localStorage.getItem(KEY) || JSON.stringify(seed()));
const readFile = (f) => new Promise((res) => { const r = new FileReader(); r.onload = () => res(r.result); r.readAsDataURL(f); });

async function mock(method, path, body) {
  await new Promise((r) => setTimeout(r, 100));
  const d = mockDb(), save = () => localStorage.setItem(KEY, JSON.stringify(d));
  const [p, qs] = path.split("?"), q = new URLSearchParams(qs || "");
  if (p === "/auth/me") return { id: ME, email: "student@campus.edu" };
  const m = p.match(/^\/listings(?:\/(mine|\d+))?(?:\/photos(?:\/(\d+))?)?$/);
  if (!m) throw new Error("Unknown mock route");
  const [, which, photoId] = m, isPhotos = p.includes("/photos");
  const item = which && which !== "mine" ? d.items.find((l) => l.id === Number(which)) : null;
  if (which && which !== "mine" && !item) throw new Error("Listing not found.");
  const own = () => { if (item.seller_id !== ME) throw new Error("You can only change your own listings."); };
  const addFiles = async (target, files) => {
    if (!files.every((f) => ["image/jpeg", "image/png"].includes(f.type))) throw new Error("Photos must be JPEG or PNG.");
    if (target.photos.length + files.length > MAX_PHOTOS) throw new Error("A listing can have at most " + MAX_PHOTOS + " photos.");
    for (const f of files) target.photos.push({ id: d.next++, position: target.photos.length, photo_url: await readFile(f) });
  };
  if (method === "GET" && !which) {
    const s = (q.get("search") || "").toLowerCase(), c = (q.get("course") || "").toLowerCase();
    return d.items.filter((l) => !l.is_sold && (l.title + " " + l.description).toLowerCase().includes(s) && (l.course || "").toLowerCase().includes(c));
  }
  if (method === "GET" && which === "mine") return d.items.filter((l) => l.seller_id === ME);
  if (method === "GET" && item && !isPhotos) return item;
  if (method === "POST" && !which) {
    const data = JSON.parse(body.get("data")), files = body.getAll("photos");
    if (!data.title || !data.description) throw new Error("Title and description are required.");
    if (files.length < 1) throw new Error("Add at least one photo.");
    const n = { id: d.next++, seller_id: ME, title: data.title, description: data.description, price: Number(data.price).toFixed(2), course: data.course ?? null, is_sold: false, photos: [], created_at: new Date().toISOString() };
    await addFiles(n, files); d.items.push(n); save(); return n;
  }
  if (method === "PATCH") { own(); Object.assign(item, body); save(); return item; }
  if (method === "DELETE" && !isPhotos) { own(); d.items = d.items.filter((l) => l !== item); save(); return null; }
  if (method === "POST" && isPhotos) { own(); await addFiles(item, body.getAll("photos")); save(); return item; }
  if (method === "DELETE" && isPhotos) { own(); item.photos = item.photos.filter((x) => x.id !== Number(photoId)); save(); return null; }
  if (method === "PUT" && isPhotos) {
    own(); const f = body.get("file"), ph = item.photos.find((x) => x.id === Number(photoId));
    if (!ph) throw new Error("Photo not found.");
    if (!["image/jpeg", "image/png"].includes(f.type)) throw new Error("Photos must be JPEG or PNG.");
    ph.photo_url = await readFile(f); save(); return item;
  }
  throw new Error("Unknown mock route");
}
