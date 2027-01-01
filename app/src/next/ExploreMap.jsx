// implements: REQ-EXPLORE-1233
import { useLayoutEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { Maps } from "../../maps/Maps.jsx";
import { REQUIREMENTS } from "../lib/data.js";
import { useI18n } from "../lib/i18n.jsx";
import { Icon } from "../lib/icons.jsx";

function Overlay({ id, dismiss, trigger }) {
  const { t } = useI18n();
  const ref = useRef(null);
  useLayoutEffect(() => {
    const dialog = ref.current;
    dialog.showModal();
    const button = trigger.current;
    return () => {
      dialog.close();
      button?.focus({ preventScroll: true });
    };
  }, [trigger]);
  return createPortal(
    <dialog ref={ref} className="map-overlay" aria-label={t("Explore Map")}
      onClick={(event) => {
        // A link back to the original spec cannot trigger a hash change.
        if (event.target.closest("a")?.getAttribute("href") === "#/req/" + id) dismiss();
      }}
      onCancel={(event) => {
        if (event.target !== event.currentTarget) return;
        event.preventDefault();
        dismiss();
      }}>
      <Maps rows={REQUIREMENTS} initialId={id} dismiss={dismiss} />
    </dialog>, document.body);
}

export function ExploreMap({ id }) {
  const { t } = useI18n();
  const [open, setOpen] = useState(false);
  const trigger = useRef(null);
  return <>
    <button className="nx-btn nx-explore" type="button" ref={trigger}
      aria-haspopup="dialog" onClick={() => setOpen(true)}>
      <Icon name="network" size={16} />{t("Explore Map")} <small>{t("Experimental")}</small>
    </button>
    {open && <Overlay id={id} trigger={trigger} dismiss={() => setOpen(false)} />}
  </>;
}
