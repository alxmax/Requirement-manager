const icon = (name, size = 19) =>
  `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${
    {
      git: '<path stroke="none" fill="currentColor" d="M12 .7A11.55 11.55 0 0 0 8.35 23.2c.58.1.8-.26.8-.56v-2.16c-3.25.68-3.94-1.37-3.94-1.37-.52-1.34-1.3-1.7-1.3-1.7-1.06-.72.08-.71.08-.71 1.17.08 1.79 1.2 1.79 1.2 1.04 1.8 2.73 1.28 3.4.98.1-.75.4-1.27.74-1.56-2.59-.3-5.31-1.29-5.31-5.77 0-1.28.45-2.31 1.2-3.13-.12-.29-.52-1.48.11-3.08 0 0 .99-.32 3.2 1.19a11 11 0 0 1 5.84 0c2.23-1.51 3.2-1.19 3.2-1.19.64 1.6.24 2.79.12 3.08a4.5 4.5 0 0 1 1.2 3.13c0 4.5-2.73 5.47-5.33 5.77.42.36.79 1.07.79 2.16v3.16c0 .31.2.68.81.56A11.55 11.55 0 0 0 12 .7Z"/>',
      map: '<path d="M2 5l7-3 6 3 7-3v17l-7 3-6-3-7 3ZM9 2v17M15 5v17"/>',
      play: '<path d="m6 4 13 8-13 8Z" fill="currentColor"/>',
      copy: '<rect x="8" y="8" width="13" height="13" rx="2"/><path d="M15 4V3H3v12h1"/>',
      cli: '<path d="m4 6 6 6-6 6m9 0h8" stroke-width="2.5"/>',
    }[name]
  }</svg>`;
const glyph = (name, n = 20) =>
  '<svg width="' +
  n +
  '" height="' +
  n +
  '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
  {
    moon: '<path d="M20.8 14.3A9 9 0 0 1 9.7 3.2a9.1 9.1 0 1 0 11.1 11.1Z"/>',
    sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/>',
    pause: '<path stroke-width="4" d="M8 5v14m8-14v14"/>',
    reset: '<path d="M3 9a9 9 0 1 1 1 9M3 3v6h6"/>',
    orbit:
      '<ellipse cx="12" cy="12" rx="10" ry="5" transform="rotate(-23 12 12)"/><circle cx="12" cy="12" r="7"/><circle cx="4" cy="17" r="1" fill="currentColor"/>',
    close: '<path d="M6 6 18 18M6 18 18 6"/>',
    replay: '<path d="M3 8a9 9 0 1 1 1 9M3 3v6h6"/><path d="m11 9 4 3-4 3Z" fill="currentColor"/>',
  }[name] +
  "</svg>";

// These illustrative snippets use the public examples/hello-drift requirement.
// Keep example tags separate from actual requirement membership annotations.
const greeting = "HELLO-GREET-001";
// The same two calls run throughout. The spec changes the expected value
// for an empty name. Its actual value changes only when the code is fixed.
const namedCall = 'greet(" Ada ")';
const emptyCall = 'greet("")';
const namedResult = '"Hello, Ada!"';
const emptyBefore = '"Hello, !"';
const emptyAfter = '"Hello, there!"';
const examples = [
  [
    "hello.py",
    "Python",
    [
      "# implements: " + greeting,
      "def greet(name):",
      '    return "Hello, {}!".format(name.strip())',
    ],
    `${namedCall} → ${namedResult}\n${emptyCall} → ${emptyBefore}`,
  ],
  [
    "test_hello.py",
    "Test suite",
    [
      "# verifies: " + greeting + "#CASE-1",
      `assert ${namedCall} == ${namedResult}`,
      `# Untested: ${emptyCall} → ${emptyBefore}`,
    ],
    "✓  1 test passed",
  ],
  [
    greeting + ".md",
    "Requirement",
    [
      "CASE-1   Trim spaces around the name.",
      `         ${namedCall} → ${namedResult}`,
      `CASE-2   ${emptyCall} → ${emptyAfter}`,
    ],
    "New rule for empty names",
  ],
  [
    "reqmap gate + test_hello.py",
    "Review",
    [
      "WARN  RM018   /   DRIFT",
      "Re-check hello.py:1",
      `Expected    ${emptyCall} → ${emptyAfter}`,
      `Actual      ${emptyCall} → ${emptyBefore}`,
    ],
    "CASE-2 fails on the unchanged code",
  ],
  [
    "hello.py + test_hello.py",
    "Fix",
    [
      "def greet(name):",
      '    name = name.strip() or "there"',
      '    return "Hello, {}!".format(name)',
      `assert ${namedCall} == ${namedResult}`,
      `assert ${emptyCall} == ${emptyAfter}`,
    ],
    "✓  2 tests passed",
  ],
];
function exampleText(scene) {
  const [file, , lines, result] = examples[scene - 1];
  return [file, ...lines, result].join("\n");
}
// Render from the same text used for assistive technology and the expanded view.
function examplePanel(scene) {
  const [title, topic, lines, result] = examples[scene - 1];
  const panel = document.createElement("div");
  panel.className = "footage";
  panel.dataset.film = scene;
  panel.innerHTML =
    '<div class="file"><strong></strong><span></span></div><div class="source"></div><div class="output"></div>';
  panel.querySelector("strong").textContent = title;
  panel.querySelector("span").textContent = topic;
  lines.forEach((line) => {
    const row = document.createElement("div");
    row.textContent = line;
    panel.querySelector(".source").append(row);
  });
  panel.querySelector(".output").textContent = result;
  return panel;
}
function revealExample(panel, progress) {
  const rows = panel.querySelectorAll(".source div,.output");
  for (let i = 0; i < rows.length; i++) {
    const fraction = Math.min(1, Math.max(0, progress * rows.length - i));
    rows[i].style.clipPath = "inset(0 " + (100 - 100 * fraction) + "% 0 0)";
  }
}

const movieScenes = [
  ["Introduction", "", "", -1],
  [
    "Code",
    "Link<br><em>the code.</em>",
    "The code trims spaces around Ada’s name. An empty field leaves a gap before the exclamation mark.",
    1,
  ],
  [
    "Tests",
    "The test<br><em>passes.</em>",
    "The test covers a name with extra spaces. Nobody has specified what to say when the field is empty.",
    2,
  ],
  [
    "Spec",
    "A new rule<br><em>lands.</em>",
    "The team adds a second case. An empty name should produce “Hello, there!” The rule for Ada stays the same.",
    0,
  ],
  [
    "Drift",
    "Same code.<br><em>Failed test.</em>",
    "The gate flags hello.py for review. Ada’s test still passes. The new test gets “Hello, !” instead of “Hello, there!”",
    1,
  ],
  [
    "Fix",
    "Close<br><em>the gap.</em>",
    "Use “there” when the trimmed name is empty. The same two inputs now give the expected greetings. A reviewer can confirm the change.",
    1,
  ],
  [
    "Review",
    "Back in<br><em>agreement.</em>",
    "One requirement, one implementation and two test cases. Explore this project’s own requirements in the live map.",
    -1,
  ],
];
const fullGlyph =
  '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6"/></svg>';
function engraving(layer) {
  const lines = (x, y, widths, c, g, h = 9) =>
    widths
      .map(
        (w, j) =>
          `<rect x="${x}" y="${y + j * g}" width="${w}" height="${h}" rx="${h / 2}" fill="${c}"/>`,
      )
      .join("");
  const azure = "#1959db";
  const spec = `<rect x="82" y="74" width="118" height="118" rx="24" fill="${azure}"/><path d="M118 97h32l16 16v55h-48Zm31 0v19h17m-36 13h24m-24 13h17" fill="none" stroke="#fff" stroke-width="6"/>${lines(238, 90, [280, 364], "#182d48", 41, 16)}${lines(83, 233, [543, 498, 536, 316], "#97adc9", 35, 10)}`;
  const code = `<g stroke="#fff" stroke-width="19" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="m161 142-81 77 81 77m111-154 81 77-81 77"/><path stroke="#bce9ff" d="M246 112 186 329"/></g>${[
    [391, 110, 221],
    [423, 147, 90],
    [423, 184, 199],
    [460, 221, 157],
    [460, 258, 83],
    [423, 295, 181],
    [391, 332, 125],
  ]
    .map(([x, y, w], i) => lines(x, y, [w], i % 2 ? "#92ddff" : "#fff", 0, 12))
    .join("")}`;
  const tests = [113, 221, 329]
    .map(
      (y, i) =>
        `<circle cx="130" cy="${y}" r="43" fill="var(--ok,${azure})"/><path d="m108 ${y} 15 15 30-32" stroke="#fff" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" fill="none"/>${lines(207, y - 23, [400 - i * 44], "#45658b", 0, 13)}${lines(207, y + 10, [248 - i * 15], "#a0b7cd", 0, 9)}`,
    )
    .join("");
  return `<svg viewBox="0 0 720 440" class="engraving" aria-hidden="true">${[spec, code, tests][layer]}</svg>`;
}
function slab(i) {
  return `<div class="plane pos${i}" aria-hidden="true"><div class="slabShadow"></div>${Array.from({ length: 11 }, (_, j) => `<div class="rim" style="transform:translateZ(-${(11 - j) * 1.45}px);--j:${j}"></div>`).join("")}<div class="panelFace">${engraving(i)}<div class="shine"></div>${[0, 1, 2, 3].map((j) => `<i class="pin pin${j}"></i>`).join("")}</div></div>`;
}

const site = document.getElementById("site");
const mapLink = '<a href="./map.html" class="btn">' + icon("map") + "Live map</a>";
function mountCinema() {
  document.getElementById("sculpture").innerHTML = [0, 1, 2].map(slab).join("");
  movieScenes.forEach(([, , , layer], scene) => {
    if (layer >= 0)
      document
        .querySelector(".pos" + layer + " .panelFace")
        .insertBefore(examplePanel(scene), document.querySelector(".pos" + layer + " .shine"));
  });
  document.getElementById("scenes").innerHTML = movieScenes
    .map(
      ([label], i) =>
        `<button data-skip="${i}" aria-label="Scene: ${label}"><b><i></i></b><span>${i ? label : "Intro"}</span></button>`,
    )
    .join("");

  const $ = (q) => site.querySelector(q),
    all = (q) => Array.from(site.querySelectorAll(q));
  addVideos($("#videos"));
  const runway = $("#runway"),
    theatre = $("#theatre"),
    set = $("#set"),
    sculpt = $("#sculpture"),
    panels = all(".plane"),
    notes = all(".note"),
    lines = all(".leader"),
    beams = all(".strand"),
    films = all(".footage"),
    stops = all("#scenes button"),
    intro = $("#opening"),
    narr = $("#narration"),
    play = $("#player"),
    orb = $("#orbit");
  const clamp = (n, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, n)),
    mix = (a, b, f) => a + (b - a) * f,
    ease = (n) => {
      n = clamp(n);
      return n * n * (3 - 2 * n);
    },
    pi = Math.PI;
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let w,
    h,
    len,
    small,
    p = 0,
    playing = false,
    playhead = 0,
    virtual = 0,
    wasFull = false,
    baseDark = false,
    stage = -1,
    t = 0,
    entry = reduced ? 1 : 0,
    turn = 0,
    lift = 0,
    target = 0,
    tip = 0,
    grab = null,
    last = performance.now(),
    jump = null,
    observing = true;
  try {
    const stored = localStorage.getItem("rm-theme");
    baseDark = stored ? stored === "night" : matchMedia("(prefers-color-scheme: dark)").matches;
  } catch {
    baseDark = matchMedia("(prefers-color-scheme: dark)").matches;
  }
  if (baseDark) applyTheme();
  // Six transitions plus a short hold on the final state. One unit is one chapter.
  const end = 6.14,
    realFull = () =>
      document.fullscreenElement === theatre || theatre.classList.contains("expanded");
  function resize() {
    w = set.clientWidth;
    h = set.clientHeight;
    small =
      (w < 780 || window.innerHeight > w * 1.03) &&
      !(window.innerHeight <= 540 && w > window.innerHeight * 1.1);
    len = Math.max(1, runway.offsetHeight - theatre.offsetHeight);
  }
  function page() {
    return realFull() ? virtual : clamp((-runway.getBoundingClientRect().top / len) * end, 0, end);
  }
  function seek(n) {
    n = clamp(n, 0, end);
    if (realFull()) virtual = n;
    else window.scrollTo({ top: (n / end) * len, behavior: "instant" });
  }
  function applyTheme() {
    document.body.classList.toggle("night", baseDark);
    const b = $("#theme");
    b.innerHTML = glyph(baseDark ? "sun" : "moon");
    b.title = baseDark ? "Light mode" : "Dark mode";
    b.setAttribute("aria-label", b.title);
  }
  function caption() {
    let name = playing ? "Pause" : p >= 6 ? "Replay" : "Play";
    play.title = name;
    play.setAttribute("aria-label", name);
    play.innerHTML = name === "Play" ? icon("play", 16) : glyph(name.toLowerCase(), 18);
    theatre.classList.toggle("running", playing);
    const nav = $("header [data-tour]");
    nav.textContent = playing ? "Pause film" : p >= 6 ? "Replay film" : "Play film";
    $("#opening [data-tour]").innerHTML =
      (playing ? glyph("pause", 15) : icon("play", 15)) + (playing ? "Pause film" : "Play film");
  }
  function pause() {
    jump = null;
    if (playing) {
      playing = false;
      caption();
    }
  }
  function skip(n, auto = false) {
    pause();
    n = clamp(n, 0, 6);
    jump = {
      from: page(),
      to: n,
      start: performance.now(),
      duration: reduced ? 0 : Math.min(860, 310 + Math.abs(n - p) * 90),
      auto,
    };
    if (Math.abs(n - p) < 0.1 || reduced) {
      seek(n);
      playhead = n;
      jump = null;
      playing = auto;
      caption();
    }
  }
  function toggle() {
    pausedByUser = playing;
    all("#videos video").forEach((v) => v.pause());
    if (playing) {
      pause();
      return;
    }
    if (p >= 5.96) {
      skip(0, true);
      return;
    }
    jump = null;
    playhead = p;
    playing = true;
    caption();
  }
  function enter(i) {
    stage = i;
    theatre.dataset.scene = i;

    intro.hidden = i !== 0;
    narr.hidden = i === 0;
    if (i) {
      const [label, title, para] = movieScenes[i];
      narr.innerHTML = `<div class="label">${label} &nbsp; / &nbsp; HELLO-GREET-001</div><h2>${title}</h2><p>${para}</p>${i === 6 ? '<div class="actions">' + mapLink + '<button class="btn" data-skip="0">Replay intro</button></div>' : ""}`;
      if (i < 6) {
        const expand = document.createElement("button");
        expand.className = "watchClip";
        expand.innerHTML = icon("play", 13) + "Replay example";
        expand.onclick = () => openClip(i);
        narr.append(expand);
        const alt = document.createElement("pre");
        alt.className = "spoken";
        alt.textContent = exampleText(i);
        narr.append(alt);
      }
    }
    for (let j = 0; j < stops.length; j++)
      stops[j].setAttribute("aria-current", i === j ? "step" : "false");
    caption();
  }
  // The same timeline drives native scrolling, chapter jumps and autoplay.
  function paint(dt) {
    const b = Math.min(5, Math.floor(p)),
      k = clamp(p - b),
      m = reduced ? Number(k >= 0.39) : ease((k - 0.115) / 0.55),
      idx = b + (k >= 0.39 ? 1 : 0);
    if (idx !== stage) {
      enter(idx);
      const hint = $("#hint");
      hint.dataset.skip = idx === 6 ? "0" : String(idx + 1);
      hint.innerHTML =
        idx === 6 ? glyph("replay", 17) + "Back to intro" : "<i></i>Scroll to explore";
    }
    const easeTurn = 1 - Math.exp(-dt * 9);
    turn += (target - turn) * easeTurn;
    lift += (tip - lift) * easeTurn;
    const fly = reduced ? 0 : Math.sin(m * pi);
    const blend = (f) => mix(f(b), f(b + 1), m);
    const wide = blend((i) => (i === 0 || i === 6 ? 1 : 0));
    const fade = 1 - (reduced ? 0 : 0.91 * Math.pow(fly, 3));
    const text = idx ? narr : intro;
    text.style.opacity = fade;
    text.style.transform =
      "translate3d(" + (small ? 0 : -35 * fly) + "px," + (small ? 10 * fly : 0) + "px,0)";
    const free = !grab && Math.abs(turn) < 0.025 && !reduced;
    const idle = free ? Math.sin(t * 0.53) * 0.09 : 0;
    const radius = small
      ? Math.min(w / 845, (h * 0.532) / 790)
      : Math.min((w * 0.565) / 833, (h * 0.876) / 800);
    const zoom = small
      ? Math.min((w * 0.924) / 720, (h * 0.47) / 440)
      : Math.min((w * 0.547) / 720, (h * 0.86) / 440);
    const startX = small ? w * 0.5 : w * 0.711,
      startY = small ? h * 0.705 : h * 0.473;
    const heroAngle = (small ? 1.12 : 1.101) + lift + (free ? 0.028 * Math.cos(t * 0.55) : 0);
    const scaleIntro = 1 - entry,
      poses = [];
    // For each layer return center, scale, tilt, roll and opacity in the current chapter.
    function pose(n, i) {
      let deck = movieScenes[n][3];
      if (deck < 0)
        return [
          startX,
          startY +
            (i - 1) * radius * 232 * (1 - 0.82 * scaleIntro) +
            (free ? Math.sin(t * 1.4 - i) * 4 : 0),
          radius * (1 + 0.11 * scaleIntro),
          heroAngle,
          (n === 6 ? -0.62 : 0.592) + turn + idle + scaleIntro * 0.7,
          1,
        ];
      let delta = i - deck;
      if (!delta)
        return [
          small ? w * 0.5 : w * 0.688,
          small ? h * 0.582 : h * 0.502,
          zoom,
          [0, 0.15, 0.105, 0.17, 0.06, 0.12][n] + lift * 0.36,
          [0, -0.061, 0.045, -0.043, 0.034, -0.025][n] + turn * 0.14,
          1,
        ];
      let sign = delta > 0 ? 1 : -1;
      return [w * (0.68 + sign * 0.15), h * (0.5 + sign * 1.12), zoom * 1.3, 1.14, sign * 0.55, 0];
    }
    for (let i = 0; i < 3; i++) {
      const a = pose(b, i),
        z = pose(b + 1, i),
        v = a.map((val, j) => mix(val, z[j], m));
      const direction = b % 2 === 0 ? 1 : -1;
      v[4] += direction * 0.23 * fly;
      v[3] += 0.19 * fly;
      v[2] *= 1 + 0.38 * fly;
      v[0] += fly * w * 0.085;
      const [x, y, s, tilt, roll, opacity] = v,
        el = panels[i];
      poses.push(v);
      el.style.transform = `translate3d(${x - 360}px,${y - 220}px,0) perspective(2350px) rotateX(${tilt}rad) rotateZ(${roll}rad) scale3d(${s},${s},${s})`;
      el.style.opacity = opacity;
      el.style.zIndex = String(5 - i + (idx && movieScenes[idx][3] === i ? 5 : 0));
      el.style.setProperty("--beam", ((t * 15 + i * 39) % 210) - 60 + "%");
      // Flat planes (touch screens) fake the rims' depth: an offset k in the plane maps to
      // k*cos(tilt) on screen, a depth d to d*sin(tilt), so k = d*tan(tilt), undone for roll.
      const depth = Math.max(-3.5, Math.min(3.5, Math.tan(tilt)));
      el.style.setProperty("--ex", (Math.sin(roll) * depth).toFixed(3));
      el.style.setProperty("--ey", (Math.cos(roll) * depth).toFixed(3));
    }
    // Project attachment points with the same perspective and Euler angles as the planes.
    function point(i, u, v) {
      let [x, y, s, tilt, roll] = poses[i];
      let dx = s * (u * Math.cos(roll) - v * Math.sin(roll)),
        dy = s * (u * Math.sin(roll) + v * Math.cos(roll)),
        f = 2350 / (2350 - dy * Math.sin(tilt));
      return [x + dx * f, y + dy * Math.cos(tilt) * f];
    }
    $("#threads").style.opacity = wide ** 2;
    orb.style.opacity = wide;
    orb.style.pointerEvents = wide > 0.7 ? "auto" : "none";
    for (let i = 0; i < 3; i++) {
      let a = point(
        i,
        ...[
          [208, -162],
          [-249, 131],
          [240, 102],
        ][i],
      );
      let x = startX + radius * [315, -395, 344][i],
        y = startY + radius * [-305, -90, 288][i];
      x = clamp(x, small ? 31 : w * 0.39, w - (small ? 32 : 55));
      y = clamp(y, 25, h - 24);
      let note = notes[i];
      note.style.left = x + "px";
      note.style.top = y + "px";
      note.style.opacity = wide;
      note.hidden = wide < 0.35;
      const theta = Math.atan2(a[1] - y, a[0] - x),
        endX = x + Math.cos(theta) * (small ? 19 : 35),
        endY = y + Math.sin(theta) * (small ? 14 : 19);
      const mid = [(endX + a[0]) * 0.5 + 12, (endY + a[1]) * 0.5 + (i === 0 ? -22 : 22)];
      let angle = Math.atan2(a[1] - mid[1], a[0] - mid[0]);
      const wing = (z) => [a[0] - 10 * Math.cos(angle + z), a[1] - 10 * Math.sin(angle + z)];
      lines[i].setAttribute(
        "d",
        `M${endX},${endY} Q${mid} ${a} M${wing(-0.43)}L${a} ${wing(0.43)}`,
      );
    }
    if (wide > 0.01)
      beams.forEach((g, j) => {
        let u = j % 2 ? 325 : -325,
          v = j < 2 ? -185 : 185;
        const path = [0, 1, 2].map((i) => point(i, u, v)),
          dir = (Math.floor(t / 2) + j) % 2;
        let u1 = (t * 0.5 + j * 0.23) % 1;
        if (dir) u1 = 1 - u1;
        const interp = (t) => {
          let i = t < 0.5 ? 0 : 1;
          return path[i].map((a, c) => mix(a, path[i + 1][c], t * 2 - i));
        };
        let [x, y] = interp(u1);
        g.children[0].setAttribute("d", "M" + path.join(" L"));
        g.children[1].setAttribute(
          "d",
          "M" + interp(clamp(u1 + (dir ? 0.08 : -0.08))) + " L" + [x, y],
        );
        for (let c of [g.children[2], g.children[3]]) {
          c.setAttribute("cx", x);
          c.setAttribute("cy", y);
        }
        g.style.opacity = u * Math.sin(poses[0][4]) + v * Math.cos(poses[0][4]) < -50 ? 0.16 : 0.93;
      });
    films.forEach((wrapper) => {
      const n = Number(wrapper.dataset.film);
      const show = blend((i) => (i === n ? 1 : 0));
      wrapper.style.opacity = show;
      if (show > 0.02) revealExample(wrapper, reduced ? 1 : clamp((p - n + 0.46) / 0.46));
    });
    stops.forEach(
      (el, j) =>
        (el.querySelector("i").style.transform =
          "scaleX(" + clamp((p - j + 0.61) / (j === 6 ? 0.61 : 1)) + ")"),
    );
  }
  function tick(now) {
    let dt = clamp((now - last) / 1000, 0, 0.2);
    last = now;
    if ((observing || realFull()) && !document.hidden) {
      if (!reduced) {
        t += dt;
        entry = 1 - (1 - entry) * Math.exp(-dt * 3.1);
      }
      if (jump) {
        let q = clamp((now - jump.start) / jump.duration);
        seek(mix(jump.from, jump.to, ease(q)));
        if (q >= 1) {
          playhead = jump.to;
          playing = jump.auto;
          jump = null;
          caption();
        }
      } else if (playing) {
        playhead += dt / (p < 0.72 ? 3 : 4.5);
        seek(playhead);
        if (playhead >= end) {
          playing = false;
          caption();
        }
      }
      let desired = page();
      if (!jump && !playing && !pausedByUser && desired > 0.04 && desired < 5.96) {
        const q = Math.floor(desired);
        const fraction = desired - q;
        if (fraction > 0.165 && fraction < 1) {
          const settle = clamp((now - lastMovement - 80) / 210);
          desired = mix(desired, q + (fraction >= 0.39 ? 1 : 0.1), ease(settle));
        }
      }
      p += (desired - p) * (reduced || playing || jump ? 1 : 1 - Math.exp(-dt * 18));
      if (Math.abs(desired - p) < 0.0008) p = desired;
      paint(dt);
    }
    requestAnimationFrame(tick);
  }
  function openClip(scene) {
    pause();
    const dlg = document.createElement("dialog");
    dlg.className = "closeup";
    dlg.setAttribute("aria-label", movieScenes[scene][0] + " example");
    dlg.innerHTML =
      '<div class="dialogBar"><strong>' +
      movieScenes[scene][0] +
      ' · example</strong><button aria-label="Close">' +
      glyph("close") +
      "</button></div><pre></pre>";
    const panel = examplePanel(scene);
    panel.setAttribute("aria-hidden", "true");
    const transcript = dlg.querySelector("pre");
    transcript.textContent = exampleText(scene);
    transcript.before(panel);
    dlg.querySelector("button").onclick = () => dlg.close();
    theatre.append(dlg);
    dlg.showModal();
    const start = performance.now();
    function replay(now) {
      if (!dlg.open) return;
      const progress = reduced ? 1 : clamp((now - start) / 3400);
      revealExample(panel, progress);
      if (progress < 1) requestAnimationFrame(replay);
    }
    dlg.onclose = () => dlg.remove();
    replay(start);
  }
  function reset() {
    target = tip = 0;
  }
  async function click(e) {
    const b = e.target.closest("button,a");
    if (!b) return;
    if (b.hasAttribute("data-home")) {
      reset();
      skip(0);
    }
    if (b.hasAttribute("data-tour") || b === play) toggle();
    if (b.hasAttribute("data-skip")) skip(+b.dataset.skip);

    const menu = $("#burger");
    const opened = b === menu && menu.getAttribute("aria-expanded") === "false";
    menu.setAttribute("aria-expanded", String(opened));
    $("#links").classList.toggle("open", opened);
    if (b.classList.contains("copy")) copyExample(b);
    if (b.matches('a[href^="#"]')) {
      pause();
      if (realFull()) {
        e.preventDefault();
        await leaveFull();
        location.hash = b.hash;
        document.querySelector(b.hash)?.scrollIntoView();
      }
    }
    if (b.id === "theme") {
      baseDark = !baseDark;
      try {
        localStorage.setItem("rm-theme", baseDark ? "night" : "day");
      } catch {}
      applyTheme();
    }
    if (b.id === "cam") reset();
    if (b.id === "fullScreen") fullscreen();
  }
  function syncFull() {
    let state = realFull();
    if (state === wasFull) return;
    wasFull = state;
    resize();
    seek(virtual);
    const btn = $("#fullScreen");
    btn.title = state ? "Exit full screen" : "Full screen";
    btn.setAttribute("aria-label", btn.title);
    btn.innerHTML = state ? glyph("close") : fullGlyph;
  }
  async function leaveFull() {
    if (document.fullscreenElement) {
      await document.exitFullscreen();
      syncFull();
    } else {
      theatre.classList.remove("expanded");
      syncFull();
    }
  }
  async function fullscreen() {
    if (realFull()) return leaveFull();
    virtual = p;
    try {
      await theatre.requestFullscreen();
    } catch {
      theatre.classList.add("expanded");
      syncFull();
    }
  }
  let pausedByUser = false,
    lastMovement = performance.now();
  function wheel(e) {
    lastMovement = performance.now();
    pausedByUser = false;
    if (e.ctrlKey || $("dialog")) return;
    pause();
    if (realFull()) {
      e.preventDefault();
      seek(virtual + (e.deltaY * end) / len);
    }
  }
  function keys(e) {
    if (
      e.target.closest("#videos") ||
      $("dialog") ||
      (!observing && !realFull()) ||
      e.metaKey ||
      e.ctrlKey ||
      e.altKey
    )
      return;
    if (e.key === "Escape") {
      pause();
      if (realFull()) leaveFull();
      else skip(0);
    }
    if (e.target === sculpt && ["ArrowLeft", "ArrowRight", "Home"].includes(e.key)) {
      e.preventDefault();
      if (e.key === "Home") reset();
      else target = clamp(target + (e.key === "ArrowLeft" ? 0.13 : -0.13), -1.6, 0.89);
      return;
    }
    if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
      e.preventDefault();
      skip(stage + (e.key === "ArrowRight" ? 1 : -1));
    }
    if (["PageUp", "PageDown", "ArrowUp", "ArrowDown", "Home", "End"].includes(e.key)) {
      pause();
      if (realFull()) {
        e.preventDefault();
        skip(
          e.key === "Home" ? 0 : e.key === "End" ? 6 : stage + (e.key.endsWith("Down") ? 1 : -1),
        );
      }
    }
    if (e.key === " " && !e.target.closest("button,a,summary")) {
      e.preventDefault();
      toggle();
    }
  }
  function pointer(e) {
    if (!e.isPrimary) return;
    if (e.target.closest("button,a,summary,dialog")) return;
    if (playing || jump) pause();
    if (e.button !== 0 || !set.contains(e.target)) return;
    grab = {
      x: e.clientX,
      y: e.clientY,
      a: target,
      l: tip,
      orig: virtual,
      id: e.pointerId,
      layer: e.target.closest(".plane"),
      drag: false,
    };
    set.setPointerCapture(e.pointerId);
  }
  function move(e) {
    if (!grab || e.pointerId !== grab.id) return;
    let dx = e.clientX - grab.x,
      dy = e.clientY - grab.y;
    if (Math.hypot(dx, dy) > 6) grab.drag = true;
    if (!grab.drag) return;
    if (realFull() && e.pointerType === "touch") {
      if (!grab.mode) grab.mode = Math.abs(dy) > Math.abs(dx) ? "seek" : "rotate";
      if (grab.mode === "seek") {
        seek(grab.orig - dy / h);
        return;
      }
    }
    target = clamp(grab.a - dx * 0.004, -1.6, 0.89);
    // A smaller rotateX brings the front edge down as the pointer moves down.
    tip = clamp(grab.l - dy * 0.002, -0.27, 0.23);
  }
  function release(e) {
    if (grab?.id !== e.pointerId) return;
    if (!grab.drag && grab.layer) {
      if (stage === 0 || stage === 6) skip([3, 1, 2][panels.indexOf(grab.layer)]);
      else if (small) openClip(stage);
    }
    grab = null;
  }
  const on = (node, event, handler, opts = {}) => node.addEventListener(event, handler, opts);
  on($("#videos"), "play", () => pause(), { capture: true });
  on(window, "scroll", () => {
    lastMovement = performance.now();
    pausedByUser = false;
  });
  on(site, "click", click);
  on(document, "keydown", keys);
  on(document, "fullscreenchange", syncFull);
  on(window, "wheel", wheel, { passive: false });
  on(window, "pointerdown", pointer);
  on(set, "pointermove", move);
  on(set, "pointerup", release);
  on(set, "pointercancel", () => (grab = null));
  on(set, "lostpointercapture", () => (grab = null));
  const resizeWatch = new ResizeObserver(resize);
  resizeWatch.observe(set);
  const obs = new IntersectionObserver(([it]) => {
    observing = it.isIntersecting;
    if (!observing && !realFull()) pause();
  });
  obs.observe(theatre);
  resize();
  paint(0.01);
  requestAnimationFrame(tick);
}

async function copyExample(button) {
  const code = button.closest(".commands").querySelector("pre");
  try {
    await navigator.clipboard.writeText(code.textContent);
    button.textContent = "Copied";
  } catch {
    const selection = getSelection(),
      range = document.createRange();
    range.selectNodeContents(code);
    selection.removeAllRanges();
    selection.addRange(range);
    button.textContent = "Selected";
  }
  setTimeout(() => (button.innerHTML = icon("copy", 16) + "Copy"), 2000);
}
mountCinema();
