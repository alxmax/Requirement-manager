# Project site (`docs/architecture.html`)

Part of the `requirement-manager` skill; [SKILL.md](../SKILL.md) links here.

`sync` keeps a project presentation page (`docs/architecture.html` under the
scanned root, `--code`) current by injecting **engine-owned, marker-delimited regions** and preserving the
authored prose between them. It is deterministic and never prompts — the *interactive*
part is your job as the skill.

**When the user wants a project/landing/architecture page, or to refresh one:**
1. Run `python scripts/reqmap.py sync` (from the dir where `requirements/` lives). It
   refreshes `docs/architecture.html` when that file already holds a marked region
   (`<!--##REQMAP:NAV##-->…<!--##/REQMAP:NAV##-->`, `…:STATS…`), and only those; your prose
   is untouched. `nav` and `stats` are refreshed together, so a page with one gets the other.
2. To CREATE a page that does not exist yet, copy [site-template.html](site-template.html) to
   `docs/architecture.html`, replace `%%REPO_NAME%%` and `%%REPO_URL%%`, write the hero marked
   `<!-- author me -->` for this repo, and run `sync`: it fills the regions.
3. For GitHub Pages, add an empty `docs/.nojekyll`, and a `docs/index.html` that redirects to
   `./architecture.html` when there is no `index.html`. Never overwrite one.

Regions and their sources: `nav` = Live Map / GitHub links (a sibling `map.html`, the git
remote or `REQMAP_REPO`; each emitted only if its target resolves); `stats` =
requirement/confirmed/layer/edge counts + engine version (from the requirement graph).

`init` writes no page. The rendered map is never copied into `docs/`
(ADR-0034): a published `docs/map.html` is built where it is published, and a `sync`
run after that copy makes the page's `nav` link to it.
