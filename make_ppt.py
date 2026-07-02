#!/usr/bin/env python3
# Generates EVAC-X_Presentation.pptx  (run: python make_ppt.py)
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

NAVY=RGBColor(0x0e,0x12,0x24); CARD=RGBColor(0x1c,0x23,0x40)
INK=RGBColor(0xea,0xf0,0xff); MUT=RGBColor(0x9a,0xa6,0xd0)
ACC=RGBColor(0xff,0x5d,0xa2); PATH=RGBColor(0x22,0xe0,0xc8)
GREEN=RGBColor(0x22,0xc5,0x5e); CODEBG=RGBColor(0x0b,0x10,0x20)
YEL=RGBColor(0xf9,0xdf,0x6d)

prs=Presentation(); prs.slide_width=Inches(13.333); prs.slide_height=Inches(7.5)
BLANK=prs.slide_layouts[6]

def bg(s,color=NAVY):
    r=s.shapes.add_shape(1,0,0,prs.slide_width,prs.slide_height)
    r.fill.solid(); r.fill.fore_color.rgb=color; r.line.fill.background(); r.shadow.inherit=False
    return r
def slide(title=None,accent=PATH):
    s=prs.slides.add_slide(BLANK); bg(s)
    if title:
        bar=s.shapes.add_shape(1,0,0,prs.slide_width,Inches(1.05))
        bar.fill.solid(); bar.fill.fore_color.rgb=CARD; bar.line.fill.background(); bar.shadow.inherit=False
        strip=s.shapes.add_shape(1,0,Inches(1.05),prs.slide_width,Inches(0.06))
        strip.fill.solid(); strip.fill.fore_color.rgb=accent; strip.line.fill.background(); strip.shadow.inherit=False
        tb=bar.text_frame; tb.margin_left=Inches(0.45); tb.word_wrap=True
        p=tb.paragraphs[0]; p.text=title; p.font.size=Pt(27); p.font.bold=True; p.font.color.rgb=INK
    return s
def body(s,left,top,w,h,lines,size=18,color=INK,gap=8):
    tb=s.shapes.add_textbox(Inches(left),Inches(top),Inches(w),Inches(h)); tf=tb.text_frame; tf.word_wrap=True
    for i,ln in enumerate(lines):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        sub=ln.startswith("  ")
        p.text=("– " if sub else "• ")+ln.strip() if ln.strip() else ""
        p.font.size=Pt(size-2 if sub else size); p.font.color.rgb=MUT if sub else color; p.space_after=Pt(gap)
    return tb
def code(s,left,top,w,h,text,size=13):
    b=s.shapes.add_shape(1,Inches(left),Inches(top),Inches(w),Inches(h))
    b.fill.solid(); b.fill.fore_color.rgb=CODEBG; b.line.color.rgb=CARD; b.shadow.inherit=False
    tf=b.text_frame; tf.word_wrap=True; tf.margin_left=Inches(0.15); tf.margin_top=Inches(0.1)
    for i,ln in enumerate(text.split("\n")):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        p.text=ln; p.font.name="Consolas"; p.font.size=Pt(size); p.font.color.rgb=RGBColor(0xcf,0xf5,0xea)
def pic(s,path,left,top,w):
    if os.path.exists(path): s.shapes.add_picture(path,Inches(left),Inches(top),width=Inches(w))

# 1 TITLE
s=prs.slides.add_slide(BLANK); bg(s)
band=s.shapes.add_shape(1,0,Inches(2.2),prs.slide_width,Inches(0.06))
band.fill.solid(); band.fill.fore_color.rgb=PATH; band.line.fill.background(); band.shadow.inherit=False
t=s.shapes.add_textbox(Inches(0.8),Inches(2.35),Inches(11.7),Inches(1.5))
p=t.text_frame.paragraphs[0]; p.text="EVAC X"; p.font.size=Pt(78); p.font.bold=True
p.font.color.rgb=PATH; p.alignment=PP_ALIGN.CENTER
t2=s.shapes.add_textbox(Inches(0.8),Inches(3.65),Inches(11.7),Inches(0.7))
p=t2.text_frame.paragraphs[0]; p.text="A Database Backend for an NYT Connections Solving Assistant"
p.font.size=Pt(24); p.font.color.rgb=INK; p.alignment=PP_ALIGN.CENTER
t3=s.shapes.add_textbox(Inches(0.8),Inches(4.7),Inches(11.7),Inches(1.6)); tf=t3.text_frame
for i,ln in enumerate(["DBMS Course Project  ·  “Building a Database Backend for a Puzzle Solver”",
        "Kushagra Gupta   ·   Nishkarsh Khandelwal   ·   Ritik Sharma   ·   Vaishnavi B"]):
    p=tf.paragraphs[0] if i==0 else tf.add_paragraph(); p.text=ln
    p.font.size=Pt(15 if i==0 else 17); p.font.color.rgb=MUT if i==0 else INK; p.alignment=PP_ALIGN.CENTER; p.space_after=Pt(10)

# 2 AIM / PROBLEM
s=slide("1 · Aim & Problem Statement",ACC)
body(s,0.7,1.4,12,5,[
 "NYT Connections: given 16 words, split them into the 4 hidden groups of 4.",
 "The catch: many words are red herrings that fit more than one group.",
 "AIM (per the brief): build a DATABASE BACKEND that powers a SOLVING ASSISTANT.",
 "  The solver needs no UI or AI — it is demonstrated through well-designed SQL queries",
 "  that retrieve candidate answers and solving insights from the database.",
 "Our assistant answers three questions with SQL:",
 "  1) What are the 4 groups?   2) Which group should I guess FIRST?   3) Which words are TRAPS?",
],19)

# 3 PUZZLE CHOICE
s=slide("2 · Puzzle Choice",ACC)
body(s,0.7,1.4,12,5,[
 "We chose NYT Connections — one of the puzzles listed in the project brief.",
 "It has clean, structured data: puzzles → 4 categories → 16 words (~470 rows total).",
 "  A design exercise, not big data (matches the scope note).",
 "It is a natural fit for a relational database and for interesting solver SQL:",
 "  grouping (GROUP BY), ranking (aggregation), window functions, joins, subqueries, range filters.",
 "Data: 12 hand-curated puzzles, each with a difficulty-graded 4×4 solution and red-herring links.",
],19)

# 4 HOW THE SOLVER WORKS
s=slide("3 · How the Solver Works (the key idea)",ACC)
body(s,0.7,1.35,12,5,[
 "We store, for every word, how strongly it SIGNALS each category — a confidence 0–1",
 "  (its true category scores high; tricky words also carry weaker links to other categories).",
 "This ASSOCIATION table is the solver's knowledge base (think: precomputed semantic similarity).",
 "Solving strategy the DB supports:",
 "  • Group each word by its strongest signal → the 4 candidate groups.",
 "  • Rank groups by average confidence → tells the player which group to guess FIRST (safest).",
 "  • Flag words whose top signal ≠ their true group → the red-herring TRAPS to avoid.",
],19)

# 5 ER
s=slide("4 · ER Diagram",ACC); pic(s,"ER_diagram.png",0.5,1.25,12.4)

# 6 SCHEMA
s=slide("5 · Relational Schema (3NF)",ACC)
code(s,0.5,1.3,12.3,2.9,
 "puzzle(puzzle_id PK, puzzle_date, title)\n"
 "category(category_id PK, puzzle_id FK, name, difficulty)   -- 1=yellow .. 4=purple\n"
 "word(word_id PK, text, category_id FK)                     -- one TRUE category\n"
 "association(word_id FK, category_id FK, confidence,        -- M:N: word signals category\n"
 "            PRIMARY KEY(word_id, category_id))",14)
body(s,0.7,4.5,12,2.2,[
 "Normalization (3NF): word has NO puzzle_id — it would be transitively dependent",
 "  (word_id → category_id → puzzle_id). We derive the puzzle through category instead.",
 "Why relational (not NoSQL): fixed structure + integrity (a word’s category, a category’s puzzle)",
 "  and the solver is all set-based JOIN / GROUP BY / window queries — SQL’s home turf.",
],16)

# 7 INDEXING
s=slide("6 · Indexing Decisions",ACC)
body(s,0.7,1.35,12,2,[
 "The solver joins association → word → category and filters by puzzle on every query.",
],20)
code(s,0.7,2.6,12,2.0,
 "CREATE INDEX idx_cat_puzzle ON category(puzzle_id);\n"
 "CREATE INDEX idx_word_cat   ON word(category_id);\n"
 "CREATE INDEX idx_assoc_word ON association(word_id);\n"
 "CREATE INDEX idx_assoc_cat  ON association(category_id);")
body(s,0.7,4.9,12,1.4,[
 "FK-column indexes turn each join lookup into an index scan instead of a full table scan —",
 "  the difference is visible in EXPLAIN ANALYZE (benchmark slide).",
],17,color=GREEN)

# 8 SOLVER QUERIES
s=slide("7 · The Solver in SQL",ACC)
code(s,0.35,1.2,12.6,2.85,
 "-- Q2 ★ Which group to guess FIRST = highest average confidence of its words\n"
 "SELECT c.name, c.difficulty, ROUND(AVG(a.confidence),3) AS group_conf\n"
 "FROM category c\n"
 "JOIN word w        ON w.category_id = c.category_id\n"
 "JOIN association a ON a.word_id = w.word_id AND a.category_id = c.category_id\n"
 "WHERE c.puzzle_id = :p\n"
 "GROUP BY c.name, c.difficulty  ORDER BY group_conf DESC;",12.5)
code(s,0.35,4.25,12.6,2.75,
 "-- Q3  Trap finder: the solver's single best guess per word vs. its TRUE group\n"
 "WITH best AS (SELECT word_id, category_id,\n"
 "     ROW_NUMBER() OVER (PARTITION BY word_id ORDER BY confidence DESC) rn\n"
 "     FROM association)\n"
 "SELECT w.text, tc.name AS true_group, bc.name AS solver_guess,\n"
 "  CASE WHEN w.category_id<>b.category_id THEN 'TRAP' ELSE 'ok' END\n"
 "FROM word w JOIN best b ON b.word_id=w.word_id AND b.rn=1 ...",12.5)

# 9 DEMO BOARD
s=slide("8 · Demo — Solved Board & Start Order",ACC)
pic(s,"connections_grid.png",0.5,1.3,8.6)
body(s,9.3,1.6,3.8,5,[
 "Puzzle: “Fruit Basket”.",
 "The solver returns the 4 groups AND ranks them by confidence.",
 "It tells the player to START with CITRUS (0.92) and leave WORLD RIVERS (0.60) for last.",
 "That mirrors the real strategy: lock in the group you’re surest of first.",
],16)

# 10 DEMO TRAP
s=slide("9 · Demo — Catching the Trap",ACC)
body(s,0.7,1.4,12,3.2,[
 "In “Fruit Basket”, AMAZON truly belongs to TECH GIANTS — but its strongest signal is to WORLD RIVERS.",
 "The trap-finder query (Q3) flags it, so the assistant warns the player before they misclick:",
],19)
code(s,0.7,3.5,12,1.7,
 "text   | true_group   | solver_guess  | flag\n"
 "-------+--------------+---------------+------\n"
 "AMAZON | TECH GIANTS  | WORLD RIVERS  | TRAP")
body(s,0.7,5.5,12,1.2,[
 "This is exactly the “solving insight” the brief asks the database to provide.",
],17,color=YEL)

# 11 QUERY COVERAGE
s=slide("10 · Query Coverage (rubric checklist)",ACC)
body(s,0.7,1.4,12,5,[
 "Q1  Join + GROUP BY        → reveal a puzzle's 4 groups",
 "Q2  Aggregation (AVG) + ranking → which group to guess first  ★",
 "Q3  Window function + CASE → trap / red-herring finder",
 "Q4  HAVING COUNT           → words that signal more than one group",
 "Q5  Range filter (confidence ≥ x) → strong vs. weak signals",
 "Q6  Multi-table join       → full solution report per puzzle",
 " ",
 "Covered: joins · subqueries · aggregation · window functions · range queries · indexing.",
],19)

# 12 UI
s=slide("11 · The Interactive UI",ACC)
body(s,0.7,1.4,7.6,5,[
 "Self-contained web app (index.html) — opens in any browser, no install.",
 "Runs the REAL SQL in the browser via sql.js (SQLite/WebAssembly).",
 "Pick a puzzle → “Reveal next group” steps through the solver's confidence order.",
 "Tiles colour into yellow/green/blue/purple; “Show trap words” rings the red herrings.",
 "Tabs show the exact SQL and its live result table.",
 "Colourful, minimal, on-theme with the real Connections palette.",
],17)
code(s,8.6,1.5,4.3,4.6,
 "Stack\n----------------\nHTML + CSS + JS\nsql.js (SQLite/WASM)\n\nDatabase\n----------------\n~470 rows\n12 puzzles\n48 categories\n192 words\n220 associations",13)

# 13 BENCHMARK
s=slide("12 · Benchmarking",ACC)
body(s,0.7,1.4,12,1.6,["EXPLAIN ANALYZE on the solver join, with vs. without the FK indexes:"],19)
code(s,0.7,3.0,12,2.2,
 "WITH    idx_assoc_word / idx_word_cat  ->  Index Scans on the joins\n"
 "WITHOUT (DROP INDEX)                   ->  Seq Scans on word / association\n\n"
 "The solver joins association→word→category for every puzzle; FK indexes keep\n"
 "each lookup at O(log n) instead of scanning the whole table.")
body(s,0.7,5.5,12,1,["Reproduce with 04_benchmark.sql."],16)

# 14 CONCLUSION
s=slide("13 · Conclusion",ACC)
body(s,0.7,1.4,12,5,[
 "EVAC X is a database backend for an NYT Connections solving assistant.",
 "The database doesn’t just store the puzzle — it actively helps SOLVE it:",
 "  it groups the words, tells you which group to guess first, and warns you about traps.",
 "Clean 3NF design, a justified relational choice, index-backed performance, and a fun live UI.",
 " ",
 "Everything the solver ‘knows’ lives in the association table — pure SQL turns it into advice.",
],20)

prs.save("EVAC-X_Presentation.pptx")
print("Saved EVAC-X_Presentation.pptx with", len(prs.slides._sldIdLst), "slides")
