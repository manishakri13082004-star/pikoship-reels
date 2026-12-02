window.__timelines = window.__timelines || {};
const END = /*END*/;
document.querySelectorAll(".draw").forEach(p => { const L = p.getTotalLength(); p.style.strokeDasharray = L; p.style.strokeDashoffset = L; p.style.opacity = 0; });
const tl = gsap.timeline({ paused: true });
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const FOCUS = [540, 1100];

function show(sel, t0, t1) { tl.set(sel, { opacity: 1 }, t0); if (t1 != null) tl.set(sel, { opacity: 0 }, t1); }
function whipIn(sel, t)  { tl.fromTo(sel, { x: 1080, filter: "blur(16px)" }, { x: 0, filter: "blur(0px)", duration: 0.28, ease: "power3.out", immediateRender: false }, t); }
function whipOut(sel, t) { tl.to(sel, { x: -1080, filter: "blur(16px)", duration: 0.28, ease: "power3.in" }, t); }
function tiltIn(sel, t)  { tl.fromTo(sel, { y: -1920, filter: "blur(12px)" }, { y: 0, filter: "blur(0px)", duration: 0.32, ease: "power3.out", immediateRender: false }, t); }
function tiltOut(sel, t) { tl.to(sel, { y: 1920, filter: "blur(12px)", duration: 0.32, ease: "power3.in" }, t); }
function cut(a, b, t, kind) {           /* scene a leaves, scene b enters at t */
  show(b, t, null);
  if (kind === "tilt") { tiltOut(a, t); tiltIn(b, t); } else { whipOut(a, t); whipIn(b, t); }
  tl.set(a, { opacity: 0 }, t + 0.34);
}
function draw(sel, t, dur, ease) { tl.set(sel, { opacity: 1 }, t); tl.to(sel, { strokeDashoffset: 0, duration: dur || 0.35, ease: ease || "power2.inOut" }, t); }
function title(id, tIn, tL2, tOut, instant) {
  tl.set(id, { opacity: 1 }, tIn);
  if (instant) { tl.set(id + " .l2", { yPercent: 0, opacity: 1 }, tIn); }
  else {
    tl.from(id + " .l1", { opacity: 0, y: 8, duration: 0.2, ease: "power2.out" }, tIn);
    tl.fromTo(id + " .l2", { yPercent: 140, opacity: 0, filter: "blur(8px)" }, { yPercent: 0, opacity: 1, filter: "blur(0px)", duration: 0.16, ease: "power3.out" }, tL2);
  }
  if (tOut) tl.to(id, { opacity: 0, duration: 0.12 }, tOut);
}
function camFrame(x, y, s) {
  return { x: Math.min(0, Math.max(1080 - 1080 * s, FOCUS[0] - x * s)), y: Math.min(0, Math.max(1920 - 1920 * s, FOCUS[1] - y * s)), scale: s };
}
function look(cam, t, x, y, s, dur, ease) { tl.to(cam, { ...camFrame(x, y, s), duration: dur || 0.001, ease: ease || "power3.inOut" }, t); }
function drift(cam, t0, t1, x, y, s0, s1) { tl.fromTo(cam, camFrame(x, y, s0 || 1), { ...camFrame(x, y, s1 || 1.05), duration: t1 - t0, ease: "none", immediateRender: false }, t0); }
function shake(cam, t, px, dur) { const n = 6, d = (dur || 0.25) / n, k = cam + " > .shake";
  for (let i = 0; i < n; i++) tl.to(k, { x: (rnd() - 0.5) * 2 * px * (1 - i / n), y: (rnd() - 0.5) * 2 * px * (1 - i / n), duration: d, ease: "none" }, t + i * d);
  tl.to(k, { x: 0, y: 0, duration: d, ease: "power2.out" }, t + n * d); }
function pop(sel, t) { tl.fromTo(sel, { scale: 0.4, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.28, ease: "back.out(2.2)" }, t); }
function pulse(sel, t) { tl.to(sel, { scale: 1.08, duration: 0.15, ease: "power2.out" }, t); tl.to(sel, { scale: 1, duration: 0.3, ease: "power2.inOut" }, t + 0.15); }
function drop(sel, t, rot) {
  tl.fromTo(sel, { y: -2400, rotation: (rot || 0) - 8 }, { y: 0, rotation: rot || 0, duration: 0.45, ease: "power4.in" }, t);
  tl.fromTo(sel, { scaleY: 0.86, scaleX: 1.06, transformOrigin: "50% 100%" }, { scaleY: 1, scaleX: 1, duration: 0.18, ease: "power2.out", immediateRender: false }, t + 0.45);
}
function slideUp(sel, t) { tl.fromTo(sel, { y: 1500, rotation: -4, opacity: 0 }, { y: 0, rotation: -1.5, opacity: 1, duration: 0.45, ease: "expo.out" }, t); }
function slideIn(sel, t, from) { tl.fromTo(sel, { x: from || 1200, opacity: 0 }, { x: 0, opacity: 1, duration: 0.4, ease: "power3.out" }, t); }

function head(id, t) { tl.set(id, { opacity: 1 }, t); }                       /* show an arrow head */
function arr(id, t, dur) { draw(id, t, dur || 0.3); head(id + "h", t + (dur || 0.3)); }   /* draw arrow + head */
function initCams(list) { list.forEach(s => tl.set("#cam" + s, { transformOrigin: "0px 0px" }, 0)); }
