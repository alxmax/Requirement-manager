// implements: REQ-MAPSPREVIEW-1226
// Development entry only. The distributed viewer still starts at src/main.jsx.
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { REPO, REQUIREMENTS } from "../src/lib/data.js";
import { loadData } from "../src/lib/loadData.js";
import { Maps } from "./Maps.jsx";
import "../src/styles/colors_and_type.css";
import "./preview.css";

function start() {
  const root = createRoot(document.getElementById("root"));
  if (!REQUIREMENTS.length) {
    root.render(<p className="maps-empty">No requirements available. Run
      {" "}<code>npm run sync -- --require</code> in app/ and reload.</p>);
    return;
  }
  const id = new URLSearchParams(location.search).get("id");
  root.render(<StrictMode>
    <Maps rows={REQUIREMENTS} initialId={id} repo={REPO} />
  </StrictMode>);
}

loadData().then(start, start);
