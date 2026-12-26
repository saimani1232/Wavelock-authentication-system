// WaveLock mobile: the same API as web/js/api.js, answered on the device by
// the local service (js/local/service.js) instead of web_app.py. The pages of
// the web UI (dashboard, sign-in, register, users) are used unchanged.

import { LocalService, ApiError } from "./local/service.js";

export { ApiError };
export const service = new LocalService();

// Start-up screen while Python, numpy / scipy and the models load (first
// visit: tens of MB, then from the browser cache).
const bootText = document.getElementById("boot-text");
const bootBar = document.getElementById("boot-bar");
const BOOT_STEPS = ["Starting Python", "Loading numpy and scipy", "Loading the WaveLock matcher", "Opening your profiles"];
if (bootText) service.progressListeners.add((t) => {
  bootText.textContent = t;
  if (bootBar) bootBar.value = Math.max(bootBar.value, BOOT_STEPS.indexOf(t) + 1);
});

// Phone feedback, driven by the status the pages already poll: a short
// vibration when a recording starts and at the result, and the screen kept
// awake while the camera runs. Both are optional browser features.
const HAPTICS_KEY = "wavelock.haptics";
export const haptics = {
  supported: typeof navigator.vibrate === "function",
  get on() { try { return localStorage.getItem(HAPTICS_KEY) !== "off"; } catch (e) { return true; } },
  set on(v) { try { localStorage.setItem(HAPTICS_KEY, v ? "on" : "off"); } catch (e) { /* private mode */ } },
};
function buzz(pattern) {
  if (haptics.supported && haptics.on) { try { navigator.vibrate(pattern); } catch (e) { /* not allowed */ } }
}

let lastFeedback = "";
function feedback(st) {
  const a = st && st.auth, r = st && st.register;
  const key = a ? `auth|${a.phase}|${a.attempt}` : r ? `reg|${r.phase}|${r.status}|${r.current_sample}` : "";
  if (key === lastFeedback) return;
  lastFeedback = key;
  if (a && a.phase === "recording") buzz(30);
  else if (a && a.phase === "result" && a.result && !a.result.too_few_frames) buzz(a.result.granted ? [40, 70, 40] : 220);
  else if (r && r.phase === "recording") buzz(30);
  else if (r && r.status === "done") buzz([40, 70, 40]);
}

let wakeLock = null, wakeWanted = false;
async function keepAwake(want) {
  wakeWanted = want;
  if (!("wakeLock" in navigator)) return;
  try {
    if (want && !wakeLock && document.visibilityState === "visible") {
      wakeLock = await navigator.wakeLock.request("screen");
      wakeLock.addEventListener("release", () => { wakeLock = null; });
    } else if (!want && wakeLock) {
      const lock = wakeLock;
      wakeLock = null;
      await lock.release();
    }
  } catch (e) { wakeLock = null; }          // low battery, or not allowed
}
// the browser drops the lock when the page is hidden: take it again on return
document.addEventListener("visibilitychange", () => { if (wakeWanted) keepAwake(true); });

function observe(st) {
  try {
    feedback(st);
    keepAwake(Boolean(st && st.camera && st.camera.state === "running"));
  } catch (e) { /* feedback must never break a page */ }
  return st;
}

function guard(fn) {
  return async (...args) => {
    try {
      return await fn(...args);
    } catch (e) {
      if (e instanceof ApiError) throw e;
      throw new ApiError(500, (e && e.message) || String(e), null);
    }
  };
}

export const api = {
  system: guard(async () => {
    try {
      return await service.system();
    } finally {
      const boot = document.getElementById("boot");
      if (boot) boot.hidden = true;
    }
  }),
  users: guard(() => service.users()),
  activity: guard((limit = 50, user = null) => service.activityLog(limit, user)),
  status: guard(async () => observe(await service.status())),
  cameras: guard(async () => [
    { index: "front", label: "Front camera (selfie)" },
    { index: "back", label: "Back camera" },
  ]),
  cameraStart: guard((cameraIndex = null) => service.cameraStart(cameraIndex)),
  cameraStop: guard(() => service.cameraStop()),
  authBegin: guard((username) => service.authBegin(username)),
  authRecord: guard(() => service.authRecord()),
  authReset: guard(() => service.authReset()),
  authEnd: guard(() => service.authEnd()),
  registerBegin: guard((username, overwrite, poseMethod, checkLevel = "standard") =>
    service.registerBegin(username, overwrite, poseMethod, checkLevel)),
  registerFaceCapture: guard(() => service.registerFaceCapture()),
  registerFaceSkip: guard(() => service.registerFaceSkip()),
  registerRecord: guard(() => service.registerRecord()),
  registerCancel: guard(() => service.registerCancel()),
  registerClose: guard(() => service.registerClose()),
  faceEnroll: guard((username) => service.faceEnroll(username)),
  faceClose: guard(() => service.faceClose()),
  benchmarkRun: guard(async () => {
    throw new ApiError(403, "The SIMULATED benchmarks run on the desktop (web_app.py --debug), not on the phone.", "debug_only");
  }),
  benchmarkStatus: guard(async () => null),
  setOptions: guard((opts) => service.setOptions(opts)),
};
