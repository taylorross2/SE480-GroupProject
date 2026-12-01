// common.js: small helpers shared by the listing pages.
export const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
export const money = (n) => "$" + Number(n).toFixed(2);

// Logged-out visitors go back to the login page.
export function requireLogin() {
  if (sessionStorage.getItem("token")) return true;
  location.href = "login.html";
  return false;
}

export function renderHeader() {
  document.getElementById("hdr").innerHTML = `<a class="brand" href="listings.html"><img src="logo.png" alt="St. Cloud State University logo"><span>Student Textbook and Item Exchange Marketplace</span></a>
    <nav aria-label="Main"><a href="listings.html">Browse</a><a href="listing-form.html">Sell an item</a><a href="listings.html?mine=1">My listings</a><button id="logout">Log out</button></nav>`;
  document.getElementById("logout").onclick = () => { sessionStorage.removeItem("token"); location.href = "login.html"; };
}
