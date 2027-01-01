"use strict";
// Aliasing with a wheel. No library, works from a file. The formulas are the same as in src/dsplab/sampling.py.

/** Frequency that the samples show, between -fs/2 and fs/2. Negative means backwards. */
function alias(f, fs) {
  const x = (f + fs / 2) % fs;
  return (x < 0 ? x + fs : x) - fs / 2;
}

/** The same for a wheel that looks equal after 1/spokes of a turn. */
function seenTurns(f, fs, spokes) {
  return alias(f * spokes, fs) / spokes;
}

/** 1 obrót, 2 obroty, 5 obrotów, 0,2 obrotu. */
function polishTurns(n) {
  const v = Number(n);
  if (!Number.isInteger(v)) return "obrotu";
  if (v === 1) return "obrót";
  return v % 10 >= 2 && v % 10 <= 4 && Math.floor(v / 10) % 10 !== 1 ? "obroty" : "obrotów";
}

if (typeof module !== "undefined") module.exports = { alias, seenTurns, polishTurns };

if (typeof document !== "undefined") {
  const TEXT = {
    en: {
      title: "How a wheel starts to turn backwards",
      lead: "The wheel turns as fast as you tell it to. The camera takes only a few pictures a second. In each picture the wheel is where it really is.",
      eye: "on your screen", camera: "in the camera", scope: "one second: the real signal, the pictures, what they show", lines: "spectrum",
      f: "turns a second", fs: "pictures a second", wheel: "wheel", bread: "cebularz, nothing repeats", spokes: "five equal spokes",
      real: "real", seen: "seen", pause: "Pause", play: "Go on", edge: "half of the pictures a second",
      forwards: "forwards", backwards: "backwards", still: "stands still", jumps: "jumps between two places, no direction",
      looks: (n, w) => `looks like ${n} ${n === "1" ? "turn" : "turns"} a second, ${w}`, back: "Back to the repository",
      note: "Your screen takes samples too. It shows about 60 pictures a second, so with more than 30 turns a second, or 6 with five equal spokes, the left wheel is wrong as well.",
      try: "Try turns / pictures:", car: "a car in a film", other: "Polski",
    },
    pl: {
      title: "Jak koło zaczyna się kręcić wstecz",
      lead: "Koło kręci się tak szybko, jak ustawisz. Kamera robi tylko kilka zdjęć na sekundę. Na każdym zdjęciu koło jest tam, gdzie jest naprawdę.",
      eye: "na Twoim ekranie", camera: "w kamerze", scope: "jedna sekunda: sygnał, zdjęcia i to, co z nich widać", lines: "widmo",
      f: "obroty na sekundę", fs: "zdjęcia na sekundę", wheel: "koło", bread: "cebularz, nic się nie powtarza", spokes: "pięć równych szprych",
      real: "naprawdę", seen: "widać", pause: "Pauza", play: "Dalej", edge: "połowa liczby zdjęć na sekundę",
      forwards: "do przodu", backwards: "wstecz", still: "stoi", jumps: "przeskakuje między dwoma miejscami, bez kierunku",
      looks: (n, w) => `wygląda jak ${n.replace(".", ",")} ${polishTurns(n)} na sekundę, ${w}`, back: "Powrót do repozytorium",
      note: "Ekran też pobiera próbki. Pokazuje około 60 obrazów na sekundę, więc powyżej 30 obrotów na sekundę, a przy pięciu równych szprychach już powyżej 6, lewe koło też jest pokazane źle.",
      try: "Spróbuj obroty / zdjęcia:", car: "auto na filmie", other: "English",
    },
  };
  const $ = (id) => document.getElementById(id);
  const state = { f: 9, fs: 10, spokes: 1, turn: 0, shot: 0, clock: 0, last: 0, playing: true, lang: "en" };
  const RED = "#ee4a42", GOLD = "#faba38", BLUE = "#70b0ff", GRID = "#1e3e48", PALE = "#aab2bc";

  // the same places for onion and poppy seeds every time, so the bread does not change between two pictures
  let seed = 7;
  const random = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
  const onion = Array.from({ length: 90 }, () => ({ r: 0.52 * Math.sqrt(random()), a: 6.2832 * random(), s: 0.035 + 0.05 * random(), b: 6.2832 * random(), c: ["#fff6d6", "#fae2a0", "#e2a854", "#ffeec4"][Math.floor(4 * random())] }));
  const poppy = Array.from({ length: 150 }, () => ({ r: 0.58 * Math.sqrt(random()), a: 6.2832 * random() }));

  function fit(canvas) {
    const k = Math.min(3, window.devicePixelRatio || 1);
    const box = canvas.getBoundingClientRect();
    if (canvas.width !== Math.round(box.width * k)) canvas.width = Math.round(box.width * k);
    if (canvas.height !== Math.round(box.height * k)) canvas.height = Math.round(box.height * k);
    const c = canvas.getContext("2d");
    c.setTransform(k, 0, 0, k, 0, 0);
    return [c, box.width, box.height];
  }

  function disc(c, r, color) {
    c.fillStyle = color;
    c.beginPath();
    c.arc(0, 0, r, 0, 6.2832);
    c.fill();
  }

  function drawWheel(canvas, turn) {
    const [c, w, h] = fit(canvas);
    c.fillStyle = "#f7f6f0";
    c.fillRect(0, 0, w, h);
    const R = Math.max(0, Math.min(w, h) / 2 - 6);
    c.save();
    c.translate(w / 2, h / 2);
    c.rotate(6.2832 * turn);
    disc(c, R, "#181a20");
    disc(c, 0.97 * R, "#2c2f38");
    disc(c, 0.9 * R, "#1e2027");
    disc(c, 0.745 * R, "#d0d4dc");
    if (state.spokes === 1) {
      const dough = c.createRadialGradient(0, 0, 0.3 * R, 0, 0, 0.68 * R);
      dough.addColorStop(0, "#f0be60");
      dough.addColorStop(1, "#ba6c22");
      disc(c, 0.68 * R, dough);
      c.lineWidth = 0.022 * R;
      for (const o of onion) {
        c.strokeStyle = o.c;
        c.beginPath();
        c.arc(o.r * R * Math.cos(o.a), o.r * R * Math.sin(o.a), o.s * R, o.b, o.b + 2.4);
        c.stroke();
      }
      c.fillStyle = "#342834";
      for (const p of poppy) c.fillRect(p.r * R * Math.cos(p.a), p.r * R * Math.sin(p.a), 0.017 * R, 0.017 * R);
      c.fillStyle = "#e62222";
      c.beginPath();
      c.moveTo(-0.075 * R, -0.955 * R);
      c.lineTo(0.075 * R, -0.955 * R);
      c.lineTo(0.03 * R, -0.28 * R);
      c.lineTo(-0.03 * R, -0.28 * R);
      c.fill();
    } else {
      disc(c, 0.69 * R, "#3a3e48");
      c.fillStyle = "#c4c8d0";
      for (let i = 0; i < 5; i++) {
        c.save();
        c.rotate((6.2832 * i) / 5);
        c.beginPath();
        c.moveTo(-0.13 * R, 0);
        c.lineTo(-0.09 * R, -0.72 * R);
        c.lineTo(0.09 * R, -0.72 * R);
        c.lineTo(0.13 * R, 0);
        c.fill();
        c.restore();
      }
      disc(c, 0.17 * R, "#c4c8d0");
    }
    disc(c, 0.075 * R, "#8a90a0");
    c.restore();
  }

  function line(c, color, width, points) {
    c.strokeStyle = color;
    c.lineWidth = width;
    c.beginPath();
    points.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y)));
    c.stroke();
  }

  function drawScope() {
    const [c, w, h] = fit($("scope"));
    c.fillStyle = "#08141c";
    c.fillRect(0, 0, w, h);
    const x = (t) => 8 + t * (w - 16), y = (v) => h / 2 - v * (h / 2 - 12);
    for (let i = 0; i <= 10; i++) line(c, GRID, 1, [[x(i / 10), 0], [x(i / 10), h]]);
    line(c, GRID, 1, [[0, y(0)], [w, y(0)]]);
    // five equal spokes: the picture repeats five times in a turn
    const real = state.f * state.spokes, seen = alias(real, state.fs);
    const curve = (f) => Array.from({ length: 1201 }, (_, i) => [x(i / 1200), y(Math.cos(6.283185307 * f * (i / 1200)))]);
    line(c, "#5a94c8", 1.2, curve(real));
    line(c, GOLD, 2.4, curve(seen));
    c.fillStyle = "#fff";
    for (let n = 0; n <= state.fs; n++) {
      c.beginPath();
      c.arc(x(n / state.fs), y(Math.cos((6.283185307 * real * n) / state.fs)), 4, 0, 6.2832);
      c.fill();
    }
  }

  function drawLines() {
    const [c, w, h] = fit($("lines"));
    c.fillStyle = "#08141c";
    c.fillRect(0, 0, w, h);
    const real = state.f * state.spokes, seen = Math.abs(alias(real, state.fs));
    const top = Math.max(12, Math.ceil(real + 1), state.fs / 2 + 1);
    const x = (f) => 12 + (f / top) * (w - 24), base = h - 22;
    c.fillStyle = "#2a2028";
    c.fillRect(x(state.fs / 2), 0, w, base);
    c.fillStyle = PALE;
    c.font = "12px Arial, sans-serif";
    c.textAlign = "center";
    const step = top > 60 ? 20 : top > 24 ? 10 : top > 14 ? 5 : 1;
    for (let v = 0; v <= top; v += step) {
      line(c, GRID, 1, [[x(v), 0], [x(v), base]]);
      c.fillText(v, x(v), h - 6);
    }
    line(c, RED, 2, [[x(state.fs / 2), 0], [x(state.fs / 2), base]]);
    line(c, BLUE, 2, [[x(real), base], [x(real), 34]]);
    line(c, GOLD, 5, [[x(seen), base], [x(seen), 22]]);
  }

  function words() {
    const t = TEXT[state.lang], seen = seenTurns(state.f, state.fs, state.spokes);
    const edge = state.fs / 2 / state.spokes;
    let way = seen > 0 ? t.forwards : t.backwards, color = seen > 0 ? "#107038" : "#b81010";
    if (Math.abs(seen) < 1e-9) [way, color] = [t.still, "#7a5200"];
    else if (Math.abs(Math.abs(seen) - edge) < 1e-9) [way, color] = [t.jumps, "#7a5200"];
    const number = String(Math.round(Math.abs(seen) * 100) / 100);
    $("answer").textContent = Math.abs(seen) < 1e-9 ? way : t.looks(number, way);
    $("answer").style.color = color;
    const comma = (v) => (state.lang === "pl" ? String(v).replace(".", ",") : String(v));
    $("fValue").textContent = comma(state.f);
    $("fsValue").textContent = comma(state.fs);
    drawScope();
    drawLines();
  }

  function language(lang) {
    state.lang = lang;
    document.documentElement.lang = lang;
    for (const el of document.querySelectorAll("[data-t]")) el.textContent = TEXT[lang][el.dataset.t];
    $("pause").textContent = TEXT[lang][state.playing ? "pause" : "play"];
    document.title = TEXT[lang].title;
    words();
  }

  function set(f, fs, spokes) {
    Object.assign(state, { f, fs, spokes });
    $("f").value = f;
    $("fs").value = fs;
    $("spokes").value = spokes;
    words();
  }

  function frame(now) {
    const dt = Math.min(0.1, (now - state.last) / 1000 || 0);
    state.last = now;
    if (state.playing) {
      state.turn = (state.turn + state.f * dt) % 1;
      state.clock += dt;
      if (state.clock >= 1 / state.fs) {
        // the picture belongs to the exact moment of the camera, not to the later moment of the screen
        const late = state.clock % (1 / state.fs);
        state.clock = late;
        state.shot = state.turn - state.f * late;
        drawWheel($("camera"), state.shot);
      }
      drawWheel($("eye"), state.turn);
    }
    requestAnimationFrame(frame);
  }

  $("f").addEventListener("input", (e) => set(Number(e.target.value), state.fs, state.spokes));
  $("fs").addEventListener("input", (e) => set(state.f, Number(e.target.value), state.spokes));
  $("spokes").addEventListener("change", (e) => set(state.f, state.fs, Number(e.target.value)));
  $("pause").addEventListener("click", () => {
    state.playing = !state.playing;
    $("pause").textContent = TEXT[state.lang][state.playing ? "pause" : "play"];
  });
  $("other").addEventListener("click", () => language(state.lang === "en" ? "pl" : "en"));
  for (const b of document.querySelectorAll("[data-set]")) b.addEventListener("click", () => set(...b.dataset.set.split(" ").map(Number)));
  window.addEventListener("resize", () => {
    words();
    drawWheel($("eye"), state.turn);
    drawWheel($("camera"), state.shot);
  });
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) state.playing = false;
  language((navigator.language || "en").startsWith("pl") ? "pl" : "en");
  drawWheel($("eye"), 0);
  drawWheel($("camera"), 0);
  requestAnimationFrame(frame);
}
