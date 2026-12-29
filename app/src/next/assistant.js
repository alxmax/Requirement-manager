// implements: ARCH-REVIEWUI-082
// implements: REQ-REVIEWUI-1221
/* The request a reader hands to an assistant to check one requirement. */
const NAMED = 12;

/** Whether `r` has a rule somebody wrote: a TODO line leaves nothing to check. */
export const hasRule = (r) => r.contract.some((rule) => !/^TODO\b/i.test(rule.trim()));

/** `made`: the requirements under `r`. `codeless`: the gate asks no code of `r`. */
export function requestFor(r, { file, made, codeless }) {
  const under = made.length > 0 && `Requirements under it: ${made.length}, the ones whose `
    + `\`satisfies:\` names ${r.id}`
    + (made.length <= NAMED ? ` (${made.map((k) => k.id).join(", ")})` : "")
    + (codeless ? "." : ". Code and tests may be linked to them and not to it.");
  return [
    `Read ${file || "the requirements folder"}, requirement ${r.id}.`,
    under,
    codeless
      ? "For each rule, say which requirements under it cover it, and what is missing."
      : "For each rule, say yes, partly or no: does the linked code do what it says? Give the file "
        + "and line of the code, the file and line of the test or \"no test\", and any setting "
        + "that makes the rule false.",
    "When a rule makes several claims, answer each one.",
    "Do not change the status.",
  ].filter(Boolean).join(" ");
}
