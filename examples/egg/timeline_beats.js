/* Egg veg ya non-veg? - beats. Times come from words.json (land props ON the spoken word: drop() lands 0.45 s after its start). */
initCams(["s1","s2","s3","s4","s5","s6","s7","s8","s9","s10","s11","s12","s13","s14","s15"]);

/* ---------- s1 hook: macro yolk + VEG / NON-VEG? ---------- */
show("#s1", 0, null);
drift("#cams1", 0, 3.6, 540, 960, 1.0, 1.08);
pulse("#vegA", 0.31); pulse("#nvA", 1.01);
shake("#cams1", 1.05, 5, 0.2);
pulse("#vegA", 2.4); pulse("#nvA", 2.8);

/* ---------- s2 three parts: diagram (mustard) ---------- */
cut("#s1", "#s2", 3.55, "whip");
drift("#cams2", 3.55, 6.2, 540, 1000, 1.0, 1.04);
drop("#dgB", 3.62); shake("#cams2", 4.07, 6, 0.2);
pulse("#dgB", 4.69);
look("#cams2", 6.2, 440, 820, 1.2, 0.4, "power3.out");
pop("#pB1", 6.25); arr("#aB1", 6.4);
look("#cams2", 7.8, 380, 1120, 1.2, 0.45, "power3.inOut");
pop("#pB2", 7.85); arr("#aB2", 8.0);
look("#cams2", 9.85, 540, 1000, 1.0, 0.4, "power3.inOut");
pop("#pB3", 9.95); arr("#aB3", 10.1);

/* ---------- s3 egg white: print + 90/10 waffle (teal) ---------- */
cut("#s2", "#s3", 10.6, "tilt");
drift("#cams3", 10.6, 15.62, 540, 1000, 1.0, 1.05);
slideUp("#prC", 10.75);
for (let k = 0; k < 90; k++) tl.to("#wf" + k, { opacity: 1, duration: 0.05 }, 12.95 + k * 0.0095);
for (let k = 90; k < 100; k++) tl.to("#wf" + k, { opacity: 1, duration: 0.05 }, 14.27 + (k - 90) * 0.03);
pop("#pC1", 13.28); pulse("#pC1", 13.86); shake("#cams3", 13.3, 5, 0.18);
pop("#pC2", 14.27); pulse("#pC2", 14.84); shake("#cams3", 14.3, 5, 0.18);

/* ---------- s4 no cells in the white (bowl) ---------- */
cut("#s3", "#s4", 15.62, "whip");
drift("#cams4", 15.62, 19.45, 420, 1060, 1.08, 1.14);
pop("#lnD", 15.8);
draw("#xDa", 16.47, 0.16); draw("#xDb", 16.6, 0.16); shake("#cams4", 16.5, 8, 0.22);
drop("#vegD", 17.87); shake("#cams4", 18.32, 9, 0.24); pulse("#vegD", 18.74);

/* ---------- s5 yolk: zoom, ring, FAT / CHOLESTEROL ---------- */
cut("#s4", "#s5", 19.45, "tilt");
tl.set("#cams5", camFrame(548, 980, 1.0), 19.45);
look("#cams5", 20.7, 548, 990, 1.5, 0.5, "expo.out");
draw("#rE", 20.95, 0.4); shake("#cams5", 21.05, 7, 0.2);
pop("#pE1", 22.24); pop("#pE2", 22.76); pulse("#pE2", 23.2);

/* ---------- s6 the whole yolk is one cell (macro) ---------- */
cut("#s5", "#s6", 23.85, "whip");
tl.set("#cams6", camFrame(538, 956, 1.35), 23.85);
look("#cams6", 25.0, 538, 1000, 1.0, 0.7, "power3.inOut");
draw("#rF", 25.9, 0.35);
drop("#bdF", 26.18); shake("#cams6", 26.63, 12, 0.28);
pop("#pF", 26.85); pulse("#bdF", 27.05);

/* ---------- s7 chick only if fertilized (mustard) ---------- */
cut("#s6", "#s7", 27.35, "whip");
drift("#cams7", 27.35, 30.3, 540, 1050, 1.0, 1.05);
drop("#egG", 27.42); arr("#aG", 27.9, 0.25); pop("#ckG", 28.0);
drop("#pG", 29.07); shake("#cams7", 29.52, 8, 0.22); draw("#tkG", 29.75, 0.3); pulse("#ckG", 29.95);

/* ---------- s8 hens lay without a rooster (farm) ---------- */
cut("#s7", "#s8", 30.3, "tilt");
drift("#cams8", 30.3, 36.5, 540, 1150, 1.0, 1.12);
pop("#pH", 33.3); draw("#xHa", 33.51, 0.15); draw("#xHb", 33.64, 0.15); shake("#cams8", 33.55, 7, 0.2);
slideUp("#wkH", 34.55);
for (let i = 0; i < 7; i++) tl.fromTo("#wkHe" + i, { opacity: 0, scale: 0.3 }, { opacity: 1, scale: 1, duration: 0.18, ease: "back.out(2.5)", immediateRender: false }, 35.06 + i * 0.11);
pulse("#wkH", 35.95);

/* ---------- s9 market eggs: tray, UNFERTILIZED, no chick (kitchen) ---------- */
cut("#s8", "#s9", 36.5, "whip");
drift("#cams9", 36.5, 42.25, 540, 1050, 1.0, 1.05);
drop("#trI", 36.45);
for (let i = 0; i < 10; i++) drop("#eI" + i, 36.95 + i * 0.14, ((i * 37) % 21) - 10);
tl.set("#unI", { opacity: 0 }, 0);
tl.fromTo("#unI", { scale: 2.4, opacity: 0, rotation: -7 }, { scale: 1, opacity: 1, rotation: -7, duration: 0.2, ease: "power4.in", immediateRender: false }, 38.65);
shake("#cams9", 38.85, 11, 0.26);
pop("#ckI", 40.95); draw("#xIa", 41.29, 0.15); draw("#xIb", 41.42, 0.15); shake("#cams9", 41.3, 7, 0.2);

/* ---------- s10 some call it veg (mustard) ---------- */
cut("#s9", "#s10", 42.25, "whip");
drift("#cams10", 42.25, 44.75, 540, 1000, 1.0, 1.05);
drop("#egJ", 42.3); drop("#vegJ", 43.51); shake("#cams10", 43.96, 9, 0.22); pulse("#vegJ", 44.2);

/* ---------- s11 LEKIN: the egg comes from the hen's body (nest) ---------- */
cut("#s10", "#s11", 44.75, "tilt");
drift("#cams11", 44.75, 47.0, 640, 1150, 1.05, 1.16);
shake("#cams11", 44.86, 10, 0.26);
draw("#rK", 45.1, 0.4); arr("#aK", 45.55, 0.3);

/* ---------- s12 FSSAI definition + NON-VEG (teal) ---------- */
cut("#s11", "#s12", 47.0, "whip");
drift("#cams12", 47.0, 50.0, 540, 1000, 1.0, 1.05);
slideUp("#cardL", 47.55);
drop("#nvL", 48.88); shake("#cams12", 49.33, 12, 0.28); pulse("#nvL", 49.6);

/* ---------- s13 packed food with the brown mark (kitchen) ---------- */
cut("#s12", "#s13", 50.0, "whip");
drop("#pkM", 50.03); shake("#cams13", 50.48, 6, 0.2);
look("#cams13", 50.95, 718, 790, 1.7, 0.45, "expo.out");
draw("#rM", 51.05, 0.3); shake("#cams13", 51.34, 6, 0.18);
look("#cams13", 51.85, 540, 1000, 1.05, 0.4, "power2.inOut");

/* ---------- s14 debate + comment (mustard) ---------- */
cut("#s13", "#s14", 52.3, "tilt");
drift("#cams14", 52.3, 56.2, 540, 1050, 1.0, 1.05);
drop("#vegN", 52.32); drop("#nvN", 52.52); pop("#qN", 53.2);
pulse("#vegN", 53.84); shake("#cams14", 53.86, 5, 0.18);
pulse("#nvN", 54.41); shake("#cams14", 54.43, 5, 0.18);
slideUp("#cmN", 55.1); pulse("#cmN", 55.6);

/* ---------- s15 end card ---------- */
cut("#s14", "#s15", 56.2, "whip");
drop("#logoQ", 56.25); drop("#subQ", 56.5);
tl.to("#subQ", { scale: 0.92, duration: 0.08 }, 57.4); tl.to("#subQ", { scale: 1, duration: 0.18, ease: "back.out(3)" }, 57.48);
tl.to("#subQ", { background: "linear-gradient(#8b8f96,#5c6068)", duration: 0.1 }, 57.5);
tl.set("#subQ .on", { opacity: 0 }, 57.52); tl.set("#subQ .off", { opacity: 1 }, 57.52); shake("#cams15", 57.42, 8, 0.22);
drift("#cams15", 57.7, END, 540, 1000, 1.0, 1.04);

/* ---------- titles ---------- */
/*TITLES*/

tl.set({}, {}, END);
window.__timelines["main"] = tl;
