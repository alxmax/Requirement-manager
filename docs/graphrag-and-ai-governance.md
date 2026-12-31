# GraphRAG and AI governance in Requirement Manager

**Start with one change to [Maps](../app/maps/PLAN.md).** When Impact is empty, show **what to inspect and why**. Link to the exact evidence. This works offline using data already in the viewer.

The [PR #577 preview](https://github.com/alxmax/Requirement-manager/pull/577) already walks dependencies. The review hints and AI workflow below are proposals.

## Where the graph falls short

At [42fa4571](https://github.com/alxmax/Requirement-manager/tree/42fa45714cceca82866111eda86f362b71dc65d1), the [export](../plugin-full/requirements/_map.json) contains 458 requirements, 139 dependency edges, 457 hierarchy edges and 2,603 code and test links. **329 of 330 confirmed code requirements have no declared dependents.** An empty Impact list is accurate, yet gives a reviewer little help.

| Evidence available for those 329 | Count | What the reviewer can conclude |
| --- | ---: | --- |
| Another confirmed code requirement tags the same implementation location | 85 | Inspect the shared location once. |
| A confirmed parent has at least one confirmed direct dependent | 175 | Inspect the parent if the change affects its contract. |
| Both | 40 | Show both reasons on the same review, counting the selection once. |
| Either | **220** | There is a place to start. Relevance still needs review. |
| Neither | 109 | Say what is unknown. Link to the selected requirement's own evidence. |

The counts measure available evidence. Reviewers still have to judge its relevance. The location check requires an exact `file:line` match.

### What a useful answer looks like

**Shared location.** [REQ-MAP-1144](../plugin-full/requirements/ARCH-MAP-007.md#the-map-carries-how-far-the-trace-reaches) has zero declared dependents. The same [export loop](../plugin-full/scripts/reqmap_engine/mapjson.py#L135-L138) carries tags for `REQ-BUGS-1117` and `REQ-BUGS-1129`. If the loop changes, check whether the bugs and fixed-bugs sections still serialize. List both IDs under **Also tagged here**. For a real diff, reuse [`gate --since`](adr/0119-changed-shared-code-is-one-review-row.md).

**Parent context.** [REQ-MAP-870](../plugin-full/requirements/ARCH-MAP-007.md#generating-_mapjsons-node-graph) satisfies `ARCH-MAP-007`. The [viewer](../plugin-full/requirements/ARCH-VIEWER-007.md) depends on that parent. If the JSON schema changes, check the [loader](../app/src/lib/loadData.js). Keep the child's direct count at zero. Offer **Review parent** on demand. The parent's preview shows 11 direct and 8 second-hop dependents, including one [deprecated requirement](../plugin-full/requirements/ARCH-AUDITRUN-076.md) at distance two. Label the deprecated item and collapse it by default.

## What to reuse and what is missing

| Area | Available today | Smallest useful addition |
| --- | --- | --- |
| Retrieval | [Search](../plugin-full/scripts/reqmap_engine/search.py) ranks IDs, text and TF-IDF matches. [Show](../plugin-full/scripts/reqmap_engine/show.py) returns contract, cases, members and frontmatter. | Resolve an exact ID first. Ask the user to choose if several candidates fit. |
| Relationships | [Export](../plugin-full/scripts/reqmap_engine/mapdata.py) separates `depends_on`, `satisfies` and members. [Maps](../app/maps/graph.js) deduplicates dependents and records a shortest path. | Explain each suggestion with its edge type or exact shared location. Keep hierarchy out of dependency counts. |
| Evidence | [Test results](adr/0120-test-results-are-read-not-run.md) can match JUnit to a case via `verifies:`. [Excerpts](../plugin-full/scripts/reqmap_engine/evidence.py) are opt-in for HTML. | Distinguish a link, a case with a test and an observed result. Show a current pass only with a matching report and revision. |
| Decisions | [Status and ownership](stability.md), [Git revisions](../plugin-full/scripts/reqmap_engine/revisions.py), [drift reasons](../plugin-full/scripts/reqmap_engine/locks.py) and [advisory AI review](../plugin-full/skills/requirement-quality-review/SKILL.md) already exist. | Cite the decision and revision. A first-run `owner: auto` confirmation still needs human review. An owner name alone cannot establish approval. |
| Agent access | [MCP](../plugin-full/scripts/reqmap_engine/mcp.py) exposes read-only tools by default. [Gate](../plugin-full/scripts/reqmap_engine/gate.py) computes the verdict independently. | Run explanations with read-only access. Keep confirmation, waivers and release outside the answer path. |

## Build in this order

### 1. Improve the empty Impact state without AI

In [graph.js](../app/maps/graph.js), index confirmed code IDs by implementation location once per loaded export. For the selected ID, remove self-links, deduplicate peers and keep the matching locations. In [Maps.jsx](../app/maps/Maps.jsx), show at most three hints initially. Expand the rest on demand. Offer a separate link to each relevant parent. Leave the existing breadth-first traversal unchanged.

Extend [graph.test.js](../app/maps/graph.test.js) with the two examples above, a same-file different-line pair, repeated tags, multiple parents and a deprecated peer. In the preview, distinguish opening the default selection from an unknown ID in the URL. Never explain a different requirement as a fallback. A hint must never create a new dependency or change the gate.

**Stop here if reviewers can already answer the question.** This step needs no new service, CLI flag, model call, persistent index or export field.

### 2. Try read-only GraphRAG if explanation is still costly

The engine currently stops at search and structured evidence. Try [graph-assisted retrieval](https://microsoft.github.io/graphrag/query/local_search/) in the existing assistant. The graph selects evidence and the model explains it. Skip entity extraction for links already declared by authors.

1. Resolve the selection with `reqmap_search` and load its dossier with `reqmap_show`. Read the map once for a known revision. If the map is stale or a source cannot be verified, disclose the gap.
2. Select the relevant clause, one path per candidate, exact locations and any matching case result. Start with one hop and up to three candidates. Expand on request. Report omitted counts. Send only permitted excerpts within a fixed context limit.
3. Return a short recommendation, supporting IDs and locations, and what remains unknown. Validate citations against the retrieved set. On an invalid reference, fall back to the evidence list. A valid reference still needs a reviewer to check the claim.

### Guardrails for the optional assistant

- **Before retrieval**, restrict inputs to the authorized workspace and revision. Treat repository text as [untrusted evidence](https://genai.owasp.org/llmrisk/llm01-prompt-injection/). A comment requesting a command or approval has no authority. Keep source local unless sending it is explicitly allowed.
- **During review**, separate observed facts from suggestions. An answer cannot write a requirement, approve a waiver, change an edge or turn an unknown result into a pass. Preserve the existing [first-run policy](adr/0127-the-first-init-confirms-what-a-test-proves.md).
- **At decision time**, reuse the PR review. For an accepted or rejected recommendation, record the reviewed SHA, requirement, cited evidence, decision and reason. Use the reviewer's authenticated identity and timestamp from the host. Include model and prompt versions if AI contributed. Recheck evidence after a relevant change. Avoid saving raw prompts or source excerpts in a second log.

These controls cover AI-assisted code review. Broader model lifecycle governance requires separate ownership, evaluation and incident handling. The [NIST AI RMF Playbook](https://www.nist.gov/itl/ai-risk-management-framework/nist-ai-rmf-playbook) provides guidance for that wider scope.

## Decide whether to keep it

Start with 20 historical changes. Before testing, have a reviewer mark the relevant locations and tests, including cases with nothing else to inspect. Compare today's Maps, the hints alone and then optional AI on the same snapshots. Rotate task order between reviewers. Measure time to the first correct decision, missed relevant items, irrelevant suggestions in the top three, unsupported claims and model cost per review.

**Proposed threshold for each addition** — reduce median review time by at least 20% against the previous version with no increase in misses or irrelevant suggestions. Reject invented citations, unsupported pass claims and unauthorized writes. These are targets for the pilot. No review-time improvement has been measured yet.

### What to defer

Keep the offline engine within [its existing budget](adr/0128-the-line-ceiling-moves-to-21500.md). The measured core uses 7,376 of 7,400 logical lines. Leave the remaining room for fixes.

| Addition | Revisit when |
| --- | --- |
| Embeddings | Real paraphrases repeatedly miss the correct requirement in the top three. |
| Graph database | Profiling shows traversal is the bottleneck after indexing the export once. |
| [Databricks Unity Catalog](https://docs.databricks.com/aws/en/data-governance/unity-catalog/) adapter | A customer needs a trace from requirements to governed tables or models using that customer's permissions. |

<details>
<summary>Reproduce the counts from the repository root with Python 3</summary>

```python
import json
from collections import defaultdict
from pathlib import Path

data = json.loads(Path("plugin-full/requirements/_map.json").read_text(encoding="utf-8"))
nodes = data["nodes"]
active = {r["id"]: r for r in nodes if r["status"] == "confirmed"}
code = [r for r in active.values() if r["level"] == "code"]
empty = {r["id"] for r in code if not r["used_by"]}
locations = defaultdict(set)
for r in code:
    for m in r["members"]:
        if m["role"] == "implements":
            locations[m["loc"]].add(r["id"])
shared = empty & {i for ids in locations.values() if len(ids) > 1 for i in ids}
parents = {i for i in empty if any(
    p in active and any(d in active for d in active[p]["used_by"])
    for p in active[i]["satisfies"]
)}
print(len(nodes), len(data["edges"]), len(data["upstream_edges"]),
      sum(len(r["members"]) for r in nodes))  # 458 139 457 2603
print(len(code), len(empty), len(shared), len(parents), len(shared & parents),
      len(shared | parents), len(empty - shared - parents))  # 330 329 85 175 40 220 109
```

</details>
