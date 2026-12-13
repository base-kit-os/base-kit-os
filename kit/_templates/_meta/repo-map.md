# Repo map

The map's source: the Mermaid block below (GitHub renders it; any model can read it). `skills/project-setup.md` adapts it to this project and, when a diagram skill is available (archify in Claude), exports `repo-map.svg` from it.

```mermaid
flowchart LR
  A["AGENTS.md + METHOD.md<br/>read first"] --> B["brief.py .<br/>where we are"]
  B --> W["[[PENDING: this project's work<br/>e.g. src/ or stages/]]"]
  W --> C["verify.py + CI ✓<br/>prove it"]
  C --> M["memory/ + problems/<br/>record"]
  M --> PR["branch + PR<br/>owner merges"]
```
