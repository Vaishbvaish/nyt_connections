# EVAC X — A Database Backend for an NYT Connections Solving Assistant
**DBMS Course Project** · Theme: *Building a Database Backend for a Puzzle Solver*
**Team:** Kushagra Gupta · Nishkarsh Khandelwal · Ritik Sharma · Vaishnavi B

## Aim (from the brief)
NYT **Connections**: sort 16 words into the 4 hidden groups of 4 — while dodging
red-herring words that fit more than one group. EVAC X is the **database backend**
that powers a **solving assistant**: a set of SQL queries that reveal the groups,
tell you which group to guess **first**, and flag the **trap** words. No AI needed —
the "solver" is the SQL. A colourful interactive UI sits on top for the demo.

---

## ▶ How to run

### 1. The interactive app (easiest — for the demo)
**Double-click `index.html`** (any browser, no install).
- Pick a puzzle, press **“Reveal next group”** to watch the solver work through the
  board in confidence order, or **“Solve all.”**
- **“Show trap words”** rings the red herrings.
- The right panel shows the **live SQL** and its **result table** (real SQL via sql.js).

### 2. The real database (PostgreSQL — for the report)
```bash
createdb evacx
psql evacx -f 01_schema.sql
psql evacx -f 02_seed_data.sql
psql evacx           # then run queries from 03_solver_queries.sql (set \set p 2)
```

### 3. Regenerate everything (optional)
```bash
python build_connections.py   # DB + index.html  (prints row counts + a demo)
python make_er.py             # ER_diagram.png
python make_grid.py           # connections_grid.png
python make_ppt.py            # EVAC-X_Presentation.pptx
```

---

## Files
| File | What it is |
|---|---|
| **`index.html`** | ⭐ Interactive Connections solver UI (runs real SQL) |
| **`EVAC-X_Presentation.pptx`** | Finished 14-slide deck |
| `ER_diagram.png` | Entity–Relationship diagram |
| `connections_grid.png` | Solved-board image used in the deck |
| `01_schema.sql` | Schema, 4 tables in 3NF + indexes (PostgreSQL) |
| `02_seed_data.sql` | 25 curated puzzles (~966 rows) |
| `03_solver_queries.sql` | Solver queries Q1–Q6 |
| `04_benchmark.sql` | EXPLAIN ANALYZE — index vs. no index |
| `build_connections.py`, `make_er.py`, `make_grid.py`, `make_ppt.py` | Generators |
| `_connections.html` | UI template used by `build_connections.py` |

---

## The database (~966 rows — a design exercise, not big data)
**25 puzzles · 100 categories · 400 words · 441 associations.**
```
puzzle(puzzle_id, puzzle_date, title)
category(category_id, puzzle_id, name, difficulty)     1=yellow .. 4=purple
word(word_id, text, category_id)                       one TRUE category
association(word_id, category_id, confidence)          M:N: word signals category
```
**Normalization (3NF):** `word` has no `puzzle_id` — it would be transitively
dependent (`word_id → category_id → puzzle_id`); we reach the puzzle via category.

**Why relational (not NoSQL):** fixed structure + integrity, and the solver is all
set-based JOIN / GROUP BY / window queries — SQL's home turf.

**Indexing:** FK-column indexes (`idx_assoc_word`, `idx_word_cat`, `idx_cat_puzzle`,
`idx_assoc_cat`) keep every join lookup at O(log n).

---

## How the solver works
Every word has an **association confidence (0–1)** to each category — high for its
true group, weaker links for red herrings (think precomputed semantic similarity).
- **Reveal groups** → group words by their strongest signal.
- **Start order** → rank groups by average confidence (guess the surest first). `Q2`
- **Traps** → flag words whose top signal ≠ their true group. `Q3`

## Demo highlights
- **“Fruit Basket”**: solver says start with CITRUS (0.92) → COLORS → TECH → RIVERS (0.60).
- **AMAZON** flagged as a **TRAP** (its strongest signal is *World Rivers*, but it's truly *Tech Giants*).
- Try **Screen Time**, **Feeling Blue**, **Music Notes** for more traps (Peacock, Soul, Pop).

## Rubric coverage
Q1 join+GROUP BY · Q2 aggregation+ranking · Q3 window function+CASE ·
Q4 HAVING COUNT · Q5 range query · Q6 cross-puzzle aggregation · indexing · benchmarking · ER · 3NF · live demo.
