// auth.js: talks to the backend auth endpoints. Used by login.html, registration.html, verify-email.html.
// While the backend is not merged, USE_MOCK = true fakes the responses in the browser.
// When the backend is ready: set USE_MOCK = false and check API_BASE with the backend teammate.

export const USE_MOCK = true;
export const API_BASE = "http://localhost:8000"; // TODO: confirm backend address (and that it allows CORS from this site)
export const HOME_PAGE = "index.html";           // where to go after a successful login
export const CAMPUS_DOMAIN = ".edu";             // TODO: set to the real SCSU email domain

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

// ---------------- MOCK (delete once the real backend is connected) ----------------
async function mock(path, body) {
  await new Promise((r) => setTimeout(r, 200));
  // A ready-made verified demo account lets you test the login page on its own.
  const demo = [{ first_name: "Demo", last_name: "Student", email: "student@campus.edu", password: "password1", token: "demo", verified: true }];
  const users = JSON.parse(localStorage.getItem("mock_auth_users") || JSON.stringify(demo));
  const save = () => localStorage.setItem("mock_auth_users", JSON.stringify(users));
  if (path === "/auth/register") {
    if (users.some((u) => u.email === body.email.toLowerCase())) throw new Error("That email is already registered.");
    const token = crypto.randomUUID();
    users.push({ ...body, email: body.email.toLowerCase(), token, verified: false }); save();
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
    const u = users.find((x) => x.email === body.email.toLowerCase() && x.password === body.password);
    if (!u) throw new Error("Email or password is incorrect.");
    if (!u.verified) throw new Error("Please verify your email first.");
    return { access_token: "mock-token" };
  }
  throw new Error("Unknown mock route");
}
