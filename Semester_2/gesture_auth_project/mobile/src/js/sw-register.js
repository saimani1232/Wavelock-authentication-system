// Offline cache (sw.js). Failure to register only means no offline start.
if ("serviceWorker" in navigator && location.protocol === "https:") {
  navigator.serviceWorker.register("sw.js").catch(() => {});
}

// "Install app": Chrome / Android offer the prompt through this event; the
// Settings page shows a button while one is available.
export const install = { prompt: null, listeners: new Set() };
const tell = () => { for (const fn of install.listeners) fn(); };
window.addEventListener("beforeinstallprompt", (e) => { e.preventDefault(); install.prompt = e; tell(); });
window.addEventListener("appinstalled", () => { install.prompt = null; tell(); });

// A new build while the app stays open: sw.js carries the build version, so
// compare it with the one seen at start whenever the app comes back to the
// front, and offer a reload once.
const versionOf = async () => {
  const res = await fetch("sw.js", { cache: "no-store" });
  const m = res.ok ? /const VERSION = "([^"]+)"/.exec(await res.text()) : null;
  return m ? m[1] : null;
};
let loaded = null, lastCheck = 0, offered = false;
versionOf().then((v) => { loaded = v; }).catch(() => {});

function offerReload() {
  const root = document.getElementById("toasts");
  if (!root || offered) return;
  offered = true;
  const btn = document.createElement("button");
  btn.type = "button";
  btn.className = "btn sm primary";
  btn.textContent = "Reload";
  btn.addEventListener("click", () => location.reload());
  const text = document.createElement("div");
  text.textContent = "A new version of WaveLock is ready. ";
  text.append(btn);
  const t = document.createElement("div");
  t.className = "toast info";
  t.setAttribute("role", "status");
  t.append(text);
  root.append(t);
}

document.addEventListener("visibilitychange", async () => {
  if (document.visibilityState !== "visible" || !loaded || offered || Date.now() - lastCheck < 5 * 60 * 1000) return;
  lastCheck = Date.now();
  try {
    const now = await versionOf();
    if (now && now !== loaded) offerReload();
  } catch (e) { /* offline */ }
});
