// implements: ARCH-DIAGRAM-084
// implements: REQ-DIAGRAM-1211
// implements: REQ-DIAGRAM-1213
/* A requirement's diagram on its page: the picture, above the text it
 * illustrates, and the board it is drawn on. */
import { useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { DIAGRAMS } from "../lib/data.js";
import { canDraw, saveDiagram } from "./confirmFile.js";
import { blank, fromSvg, isBlank, toSvg } from "./drawing.js";
import { mountBoard } from "./board.js";
import { useWords } from "./text.jsx";

function download(name, svg) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([svg], { type: "image/svg+xml" }));
  a.download = name; a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

function Board({ r, model, old, close }) {
  const { t } = useWords();
  const at = useRef(null);
  useEffect(() => {
    let busy = false;
    const board = mountBoard(at.current, { model, title: r.title || r.id, t, cancel: close,
      keep: (m) => download(r.id + ".svg", toSvg(m)),
      done: async (m, changed) => {
        if (busy) return;
        // unchanged, it is saved only to say that it still fits the text
        if (!changed && !old) { close(); return; }
        busy = true;
        try { await saveDiagram(r.id, isBlank(m) ? "" : toSvg(m)); close(); } catch (e) {
          busy = false; board.fail(t(String(e.message || e)));
        }
      } });
    return board.destroy;
  }, []);
  return createPortal(<div className="nx nx-board" ref={at} role="dialog" aria-modal="true"
    aria-label={t("Diagram")} />, document.body);
}

export function Diagram({ r }) {
  const { t } = useWords();
  const [open, setOpen] = useState(false);
  const button = useRef(null);
  const held = DIAGRAMS[r.id], model = held ? fromSvg(held.svg) : blank();
  const mayEdit = canDraw(r) && !!model;
  if (!held && !mayEdit) return null;
  const edit = () => setOpen(true);
  const close = () => { setOpen(false); if (button.current) button.current.focus(); };
  const board = open && <Board r={r} model={model} old={!!held && held.old} close={close} />;
  if (!held) {
    return <><button type="button" className="nx-btn nx-draw" ref={button} onClick={edit}>
      {t("Add a diagram")}</button>{board}</>;
  }
  const names = model ? model.boxes.map((b) => b.t.split("\n")[0]).join(", ") : "";
  return (
    <section className="nx-card nx-diagram">
      <div className="nx-diagram-h">
        <div><h2 className="nx-h3">{t("Diagram")}</h2>
          <p>{t("Only an illustration. What was agreed is the text below.")}
            {!model && " " + t("Made in another program, so it can only be viewed here.")}</p></div>
        {mayEdit && <button type="button" className="nx-btn" ref={button} onClick={edit}>
          {t("Edit the diagram")}</button>}
      </div>
      {held.old && <p className="nx-diagram-old" role="status">
        {t("The requirement's text changed after this drawing. Check that it is still right.")}</p>}
      {/* an image runs no script, whoever wrote the file */}
      <div className="nx-diagram-pic" onDoubleClick={mayEdit ? edit : undefined}>
        <img src={"data:image/svg+xml;charset=utf-8," + encodeURIComponent(held.svg)}
          alt={names ? t("Diagram: {x}", { x: names }) : t("Diagram")} draggable="false" /></div>
      {board}
    </section>
  );
}
