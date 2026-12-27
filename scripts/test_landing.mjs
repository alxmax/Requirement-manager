// Offline checks for GitHub Pages. Run with node --test scripts/test_landing.mjs.
import assert from "node:assert/strict";
import { readFileSync, existsSync, statSync } from "node:fs";
import { test } from "node:test";
import { Script } from "node:vm";

const docs = new URL("../docs/", import.meta.url);
// A Windows checkout (core.autocrlf) has CRLF, while a JS template literal always yields LF.
const read = (file) => readFileSync(new URL(file, docs), "utf8").replace(/\r\n/g, "\n");
const index = read("index.html");

test("the project URL opens the presentation and loads its local assets in order", () => {
  assert.doesNotMatch(index, /http-equiv=["']refresh/i);
  for (const id of ["theatre", "sculpture", "scenes", "videos", "start"]) {
    assert.ok(index.includes(`id="${id}"`), id);
  }
  assert.match(index, /href="\.\/architecture\.html"/);
  assert.match(index, /href="\.\/map\.html"/); // map.html is generated during deployment
  const files = Array.from(index.matchAll(/<script defer src="([^"]+)"/g), (m) => m[1]);
  assert.deepEqual(
    files,
    ["videos", "gallery", "cinema"].map((n) => `./presentation/${n}.js`),
  );
  for (const file of files) new Script(read(file), { filename: file });
  const css = "./presentation/landing.css";
  assert.ok(index.includes(`href="${css}"`));
  const fonts = [...read(css).matchAll(/url\(["']?([^"')]+\.woff2)/g)];
  assert.ok(fonts.length);
  for (const [, path] of fonts) assert.ok(existsSync(new URL(path, new URL(css, docs))), path);
});

test("a shared link has a preview, and every file the head names is there", () => {
  const site = "https://alxmax.github.io/Requirement-manager/";
  const image = index.match(/property="og:image"\s+content="([^"]+)"/)[1];
  assert.ok(image.startsWith(site), image); // crawlers do not resolve relative URLs
  const png = readFileSync(new URL(image.slice(site.length), docs));
  assert.deepEqual([png.readUInt32BE(16), png.readUInt32BE(20)], [1200, 630]);
  const icon = index.match(/rel="icon"[^>]*href="([^"]+)"/)[1];
  assert.ok(existsSync(new URL(icon, docs)), icon);
});

test("the quickstart installs the plugin with the commands the integration guide gives", () => {
  const cards = [...index.matchAll(/<pre>\n([\s\S]*?)<\/pre/g)].map((m) => m[1]);
  assert.equal(cards.length, 2);
  assert.match(cards[0], /^\/plugin marketplace add .+\n\/plugin install .+$/);
  assert.ok(read("integrations.md").replace(/\r/g, "").includes(cards[0]));
  assert.equal(index.match(/class="copy"/g).length, cards.length);
});

test("walkthroughs retain the release videos and link to shipped slides", () => {
  const script = new Script(read("presentation/videos.js") + "\nwalkthroughVideos");
  const entries = script.runInNewContext();
  const sources = new Set();
  for (const entry of entries) {
    assert.ok(entry.title.trim());
    if (!entry.src) continue; // announced, not yet playable
    assert.ok(entry.description.trim());
    assert.ok(!sources.has(entry.src), entry.title);
    sources.add(entry.src);
    if (entry.src.startsWith("./")) {
      const file = new URL(entry.src, docs);
      assert.ok(existsSync(file), entry.src);
      // the plugin directory refuses a repository file over 5 MiB
      assert.ok(statSync(file).size < 5 * 1024 * 1024, entry.src);
    }
    if (entry.poster) assert.ok(existsSync(new URL(entry.poster, docs)), entry.poster);
    for (const [, path] of entry.slides || []) assert.ok(existsSync(new URL(path, docs)), path);
  }
  const originals = [...read("architecture.html").matchAll(/<source src="([^"]+\.mp4)"/g)];
  assert.ok(originals.length >= 2);
  for (const [, url] of originals) assert.ok(sources.has(url), url);
});

test("the close-up transcript stays in the accessibility tree on every viewport", () => {
  // openClip() hides the rendered panel from assistive tech, so the <pre> is the only copy
  assert.match(read("presentation/cinema.js"), /panel\.setAttribute\("aria-hidden", "true"\)/);
  const css = read("presentation/landing.css");
  const rules = [...css.matchAll(/\.closeup pre\s*\{([^}]*)\}/g)];
  assert.ok(rules.length >= 2);
  for (const [, body] of rules) assert.doesNotMatch(body, /display:\s*none|visibility:\s*hidden/);
  assert.match(rules[0][1], /clip-path: inset\(50%\)/);
});

test("nothing on the presentation page blurs content behind it on the GPU", () => {
  // backdrop-filter over the theatre's 3D layers and videos killed iOS Safari (v8.36.1);
  // the ban is page-wide so a modal backdrop cannot reintroduce it.
  for (const file of ["index.html", "presentation/landing.css"])
    assert.doesNotMatch(read(file), /backdrop-filter/i);
});

test("night mode follows the system theme and survives a reload", () => {
  // The page must read the OS preference on load (phone bug: dark system, light page)
  // and remember a manual override; storage access is guarded for private mode.
  const cinema = read("presentation/cinema.js");
  assert.match(cinema, /prefers-color-scheme: dark/);
  assert.match(cinema, /localStorage\.getItem\("rm-theme"\)/);
  assert.match(cinema, /localStorage\.setItem\("rm-theme"/);
  const html = read("index.html");
  assert.match(html, /name="theme-color"[\s\S]*?prefers-color-scheme: dark/);
});

test("touch screens draw the sculpture's planes flat", () => {
  // 3 planes x (11 rims + shadow + face) as preserve-3d layers ran iOS Safari out of GPU
  // memory on load; touch and narrow viewports must flatten each plane into one layer.
  const css = read("presentation/landing.css");
  const block = css.match(/@media \(pointer: coarse\), \(max-width: 779px\) \{([\s\S]*?)\n\}/);
  assert.ok(block, "touch media block");
  assert.match(block[1], /\.plane\s*\{[^}]*transform-style:\s*flat/);
  assert.match(block[1], /\.rim\s*\{[^}]*transform:[^;]*var\(--ey[^;]*!important/);
  // A fixed offset grows as a plane turns face-on, the reverse of real depth; the offset
  // must follow each plane's tilt and roll, which cinema.js publishes every frame.
  const cinema = read("presentation/cinema.js");
  assert.match(cinema, /Math\.tan\(tilt\)/);
  assert.match(cinema, /setProperty\("--ex"/);
  assert.match(cinema, /setProperty\("--ey"/);
});

test("the film keeps both inputs stable and only fixes the empty greeting after drift", () => {
  // Read the same transcripts as the replay dialog without mounting a browser UI.
  const source = read("presentation/cinema.js").replace(/mountCinema\(\);\s*$/, "");
  const story = new Script(source + "\n[1, 2, 3, 4, 5].map(exampleText)");
  const [code, tests, spec, drift, fix] = story.runInNewContext({
    document: { getElementById: () => null },
  });
  const original = read("../examples/hello-drift/hello.py").trim();
  assert.ok(code.includes(original));
  const named = 'greet(" Ada ")';
  const empty = 'greet("")';
  const contract = read("../examples/hello-drift/requirements/HELLO-GREET-001.md");
  for (const [call, expected] of [[named, '"Hello, Ada!"'], [empty, '"Hello, there!"']]) {
    assert.ok(contract.includes(call) && contract.includes(expected));
    assert.ok(spec.includes(call + " → " + expected));
    assert.ok(fix.includes("assert " + call + " == " + expected));
  }
  assert.ok(tests.includes('assert greet(" Ada ") == "Hello, Ada!"'));
  for (const scene of [code, tests, drift]) assert.ok(scene.includes('greet("") → "Hello, !"'));
  for (const scene of [code, tests]) assert.ok(!scene.includes("there"));
  assert.ok(drift.includes('greet("") → "Hello, there!"'));
  assert.ok(fix.includes('name.strip() or "there"'));
});

test("dragging the front edge follows the pointer on both axes", () => {
  // Exercise the page's actual pointer handler with a stationary starting pose.
  const source = read("presentation/cinema.js");
  const handler = source.match(/  function move\(e\) \{[\s\S]*?\n  \}/)[0];
  const move = new Script(handler + "\nmove(event)");
  function drag(x, y) {
    const context = {
      grab: { id: 1, x: 0, y: 0, a: 0, l: 0 },
      event: { pointerId: 1, clientX: x, clientY: y, pointerType: "mouse" },
      realFull: () => false,
      clamp: (n, lo, hi) => Math.max(lo, Math.min(hi, n)),
      target: 0,
      tip: 0,
    };
    move.runInNewContext(context);
    return context;
  }
  // The near edge projects to (-sin(roll), cos(roll) * cos(tilt)).
  // Around the initial pose, decreasing either angle increases its screen coordinate.
  for (const sign of [-1, 1]) {
    const vertical = drag(0, sign * 60);
    assert.ok(sign * vertical.tip < 0);
    assert.equal(vertical.target, 0);
    const horizontal = drag(sign * 60, 0);
    assert.ok(sign * horizontal.target < 0);
    assert.equal(horizontal.tip, 0);
  }
});
