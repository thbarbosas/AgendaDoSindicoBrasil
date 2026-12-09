# Graph Report - agendadosindicobrasil  (2026-12-08)

## Corpus Check
- 5 files · ~24,787 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 42 nodes · 61 edges · 9 communities (5 shown, 4 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1c6856da`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- steps
- graphify.yml
- on
- card
- gerar
- secao_html
- extras
- README.md

## God Nodes (most connected - your core abstractions)
1. `gerar()` - 11 edges
2. `card()` - 10 edges
3. `steps` - 5 edges
4. `d()` - 5 edges
5. `quando()` - 4 edges
6. `falta()` - 4 edges
7. `extras()` - 4 edges
8. `secao_html()` - 4 edges
9. `on` - 3 edges
10. `push` - 3 edges

## Surprising Connections (you probably didn't know these)
- `card()` --calls--> `d()`  [EXTRACTED]
  newsletter/gerar_email.py → newsletter/gerar_email.py  _Bridges community 5 → community 4_
- `card()` --calls--> `extras()`  [EXTRACTED]
  newsletter/gerar_email.py → newsletter/gerar_email.py  _Bridges community 7 → community 4_
- `gerar()` --calls--> `extras()`  [EXTRACTED]
  newsletter/gerar_email.py → newsletter/gerar_email.py  _Bridges community 7 → community 5_
- `secao_html()` --calls--> `card()`  [EXTRACTED]
  newsletter/gerar_email.py → newsletter/gerar_email.py  _Bridges community 4 → community 6_
- `gerar()` --calls--> `defs_secoes()`  [EXTRACTED]
  newsletter/gerar_email.py → newsletter/gerar_email.py  _Bridges community 6 → community 5_

## Import Cycles
- None detected.

## Communities (9 total, 4 thin omitted)

### Community 0 - "steps"
Cohesion: 0.22
Nodes (9): runs-on, steps, jobs, graph, name, run, uses, with (+1 more)

### Community 1 - "graphify.yml"
Cohesion: 0.29
Nodes (6): concurrency, cancel-in-progress, group, name, permissions, contents

### Community 3 - "on"
Cohesion: 0.40
Nodes (5): on, push, workflow_dispatch, branches, paths-ignore

### Community 4 - "card"
Cohesion: 0.40
Nodes (5): botao(), card(), nolink(), org_ok(), selo()

### Community 5 - "gerar"
Cohesion: 0.83
Nodes (4): d(), falta(), gerar(), quando()

## Knowledge Gaps
- **4 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `jobs` connect `steps` to `graphify.yml`?**
  _High betweenness centrality (0.117) - this node is a cross-community bridge._