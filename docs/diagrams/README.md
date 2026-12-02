# Diagrams

For the slides and report ([#23](https://github.com/MehulPardeshi/de-group5-project/issues/23)).

| File | Shows |
| --- | --- |
| `pipeline.png` | The four sources and the four layers (`raw` → `clean` → `integrated` → `serving`), then the analysis |
| `star_schema.png` | The serving tables, their grain and row counts, the joins, and which question reads which table |

Rebuild (no database needed):

```bash
.venv/bin/python docs/diagrams/make_diagrams.py
```
