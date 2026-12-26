// implements: ARCH-REVIEWUI-082
// implements: REQ-REVIEWUI-1186
/* The review UI or the classic viewer, whichever the reader last chose. Both
 * read the same map, so a repository can be looked at in each. */
import { useState } from "react";
import App from "../App.jsx";
import NextApp from "./NextApp.jsx";
import { useI18n } from "../lib/i18n.jsx";

const KEY = "reqmap.viewer.ui";
const read = () => {
  try { return window.localStorage.getItem(KEY) === "classic"; } catch { return false; }
};

export function Shell() {
  const { t } = useI18n();
  const [classic, setClassic] = useState(read);
  const choose = (on) => {
    setClassic(on);
    try { window.localStorage.setItem(KEY, on ? "classic" : "next"); } catch { /* not fatal */ }
  };
  if (!classic) return <NextApp classic={() => choose(true)} />;
  return (
    <>
      <App />
      <button type="button" className="nx-switch" onClick={() => choose(false)}>
        {t("New view")}</button>
    </>
  );
}
