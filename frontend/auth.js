// auth.js: talks to the backend auth endpoints. Used by login.html, registration.html, verify-email.html.
// While the backend is not merged, USE_MOCK = true fakes the responses in the browser.
// When the backend is ready: set USE_MOCK = false and check API_BASE with the backend teammate.

export const USE_MOCK = false;
export const API_BASE = "http://localhost:8000"; // TODO: confirm backend address (and that it allows CORS from this site)
export const HOME_PAGE = "listings.html";           // where to go after a successful login
export const CAMPUS_DOMAIN = "@go.stcloudstate.edu";             // TODO: set to the real SCSU email domain

// Show a message using textContent (never innerHTML) so server text can't inject HTML.
export function showMessage(box, text, bad = false) {
  box.textContent = text;
  box.className = "msg " + (bad ? "bad" : "ok");
}

async function post(path, body) {
  if (USE_MOCK) return mock(path, body);
  let res;
  try {
    res = await fetch(API_BASE + path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  } catch { throw new Error("Could not reach the server. Try again later."); }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    // FastAPI sends { detail: "text" } for most errors and a list for validation errors.
    throw new Error(typeof data.detail === "string" ? data.detail : "Please check your information and try again.");
  }
  return data;
}

export const login = (email, password) => post("/auth/login", { email, password });
export const register = (info) => post("/auth/register", info); // { first_name, last_name, email, password }
export const verifyEmail = (token) => post("/auth/verify-email", { token });

// Logs in and stores the token, but only if the server really sent a non-empty access_token.
export async function loginAndStore(email, password) {
  const data = await login(email, password);
  const token = data && data.access_token;
  if (typeof token !== "string" || !token.trim()) throw new Error("Login failed: the server did not send a valid login token. Please try again.");
  sessionStorage.setItem("token", token); // TODO: confirm with backend how the token should be stored and sent
}

// ---------------- MOCK (delete once the real backend is connected) ----------------
// Fake test accounts live in the code, so no password the user types is ever saved anywhere.
const DUMMY_ACCOUNTS = {
  "student@campus.edu": { password: "password1", verified: true },
  "unverified@campus.edu": { password: "password1", verified: false },
  "notoken@campus.edu": { password: "password1", verified: true, noToken: true }, // simulates a bad server reply
};

async function mock(path, body) {
  await new Promise((r) => setTimeout(r, 200));
  const users = JSON.parse(localStorage.getItem("mock_auth_users") || "[]");
  users.forEach((u) => delete u.password); // scrub anything saved by an older version
  const save = () => localStorage.setItem("mock_auth_users", JSON.stringify(users));
  if (path === "/auth/register") {
    if (users.some((u) => u.email === body.email.toLowerCase())) throw new Error("That email is already registered.");
    const { password, ...safe } = body; // the password is dropped, never stored
    const token = crypto.randomUUID();
    users.push({ ...safe, email: body.email.toLowerCase(), token, verified: false }); save();
    const link = new URL("verify-email.html?token=" + token, location.href).href;
    console.log("MOCK verification email link:", link);
    return { message: "Check your email.", mock_verify_link: link };
  }
  if (path === "/auth/verify-email") {
    const u = users.find((x) => x.token === body.token);
    if (!u) throw new Error("This verification link is invalid or has expired.");
    u.verified = true; save();
    return { message: "Your email is verified." };
  }
  if (path === "/auth/login") {
    const acct = DUMMY_ACCOUNTS[body.email.toLowerCase()];
    if (!acct || acct.password !== body.password) throw new Error("Email or password is incorrect.");
    if (!acct.verified) throw new Error("Please verify your email first.");
    return acct.noToken ? { access_token: "" } : { access_token: "mock-token" };
  }
  throw new Error("Unknown mock route");
}
