// implements: ARCH-REVIEWUI-082
// implements: REQ-REVIEWUI-1197
/* A `## Verify intent` question, read as something to choose from: the options
 * its author wrote into it, and the one they recommend. Pure. */

const REC_RE = /(?:^|[\s*])(?:Recomandarea?|Recommendation|Recommended|Empfehlung)\s*:\s*/i;
const MARK_RE = /(?:^|\s)(\(?)([A-Ha-h])\)\s+/g;
const LEAD_RE = /[\s,;:.]*(?:Variante|Op(?:ț|t)iuni|Alegeri|Alege|Candidate|Options?|Choices|Choose|Optionen)?\s*:?\s*$/i;
const LABEL_RE = /(?:^|[\s.?!])(?:Variante|Op(?:ț|t)iuni|Alegeri|Alege|Candidate|Options?|Choices|Choose|Optionen)\s*:\s*$/i;
const OWN_RE = /\s*\*?\((?:recommended|recomandat[ăa]?|empfohlen)\)\*?/i;
const WANTS_RE = /\bconfirm|\bbestätig|\bde decis\b|\bto decide\b|\bzu entscheiden\b/i;
const ASKS_RE = /\?|\bconfirm|\bbestätig/i;

/** The same text with what is inside code spans blanked, so a letter and a
 * bracket in code are never an option. */
const masked = (s) => s.replace(/`[^`]*`/g, (m) => "`" + "_".repeat(m.length - 2) + "`");

/* The longest run a, b, c … of marks written the same way. */
function chainOf(marks) {
  let best = [];
  marks.forEach((m, i) => {
    if (m.letter.toLowerCase() !== "a") return;
    const run = [m];
    marks.slice(i + 1).forEach((n) => {
      if (n.open === m.open
        && n.letter.charCodeAt(0) === run[run.length - 1].letter.charCodeAt(0) + 1) run.push(n);
    });
    if (run.length > best.length) best = run;
  });
  return best.length > 1 ? best : [];
}

const trim = (s) => s.replace(/\s+/g, " ").trim()
  .replace(/(?:[\s,;]|\s(?:sau|ori|or|oder))+$/i, "").replace(/[?.]$/, "").trim();

/* The letters a recommendation opens with: "B, because", "(a), with", "A și B". */
function named(rec, letters) {
  const out = [];
  let rest = rec;
  for (;;) {
    const m = /^\s*(?:(?:și|si|and|und|\+|,)\s*)?(\(?)([A-Ha-h])(\)?)(?=[\s.,;:—–-]|$)/.exec(rest);
    if (!m || !letters.includes(m[2]) || (/[a-z]/.test(m[2]) && !m[3])) break;
    out.push(m[2]);
    rest = rest.slice(m[0].length);
  }
  return out;
}

/* What is asked, apart from the paragraph around it: the sentence that runs
 * into the options, else the last one with a question mark, else the one that
 * wants a confirmation or a decision, else the first. */
function split(text, last) {
  const plain = masked(text), at = [0];
  for (const m of plain.matchAll(/[.!?][”"“)]?\s+(?=[„“"(]?\p{Lu})/gu)) at.push(m.index + m[0].length);
  const parts = at.map((from, i) => ({ from, to: at[i + 1] || text.length }));
  const own = last ? parts[parts.length - 1]
    : parts.filter((p) => plain.slice(p.from, p.to).includes("?")).pop()
      || parts.find((p) => WANTS_RE.test(plain.slice(p.from, p.to))) || parts[0];
  return { text: text.slice(own.from, own.to).trim(),
    around: (text.slice(0, own.from) + text.slice(own.to)).trim() };
}

/** `{text, around, options: [{letter, text, best}], many, why, notes}`. With no option
 * in the text, `options` holds the recommendation alone, or nothing. `asks` is
 * false for a note that asks nothing. */
export function readQuestion(q) {
  const cut = REC_RE.exec(masked(q));
  const labels = q.search(/\n\*(?!\()/);
  const end = cut && (labels < 0 || cut.index < labels) ? cut.index : labels < 0 ? q.length : labels;
  const head = q.slice(0, end);
  let why = cut && cut.index === end ? q.slice(cut.index + cut[0].length).trim() : "";
  const notes = cut && cut.index === end ? "" : q.slice(end).trim();
  const plain = masked(head), marks = [];
  for (const m of plain.matchAll(MARK_RE)) {
    marks.push({ at: m.index, from: m.index + m[0].length, open: m[1], letter: m[2] });
  }
  const run = chainOf(marks), best = named(why, run.map((m) => m.letter));
  const options = run.map((m, i) => {
    const text = head.slice(m.from, i + 1 < run.length ? run[i + 1].at : head.length);
    return { letter: m.letter, text: trim(text.replace(OWN_RE, "")),
      best: best.includes(m.letter) || OWN_RE.test(text) };
  });
  if (why && !options.some((o) => o.best)) {
    options.push({ letter: "", text: trim(why), best: true });
    why = "";
  }
  const lead = run.length ? head.slice(0, run[0].at) : head;
  const said = (run.length ? lead.replace(LEAD_RE, "") : head).trim();
  const into = run.length > 0 && !LABEL_RE.test(lead) && /[^?.!]:\s*$/.test(lead);
  // "is right: (a) …": the colon stood where the question mark goes
  return { ...split(said.replace(/^\*\*([^*]+)\*\*$/, "$1") + (into ? "?" : ""), into), options, many: options.filter((o) => o.best).length > 1, why, notes,
    asks: run.length > 0 || ASKS_RE.test(q) };
}

const ALSO_RE = /\n\*(?:Also decides|Decide și|Entscheidet auch):\*([^\n]*)/i;

/** The other requirements the answer settles, by id.
 * implements: REQ-REVIEWUI-1232 */
export const alsoDecides = (q) => [...new Set(
  [...((ALSO_RE.exec(q) || [])[1] || "").matchAll(/\[\[\s*([^\]\s]+)\s*\]\]/g)].map((m) => m[1]))];

/** Whether the reader can agree without opening it: lettered options, and one of
 * them recommended. implements: REQ-REVIEWUI-1231 */
export const isClear = (ask) => ask.options.length > 1 && ask.options.every((o) => o.letter)
  && ask.options.filter((o) => o.best).length === 1;

/** The answer as one line of the file: what was chosen, then what was typed. */
export const answerText = (chosen, typed) => [
  chosen.map((o) => (o.letter ? `${o.letter}) ${o.text}` : o.text)).join("; "), typed.trim(),
].filter(Boolean).join(" — ");
