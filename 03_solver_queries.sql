-- ============================================================
-- EVAC X · NYT Connections — Solver queries (PostgreSQL)
-- The "solver" IS these SQL queries. Set the puzzle first, e.g.:
--    \set p 2
-- ============================================================

-- ============================================================
-- Q1  Reveal a puzzle's 4 groups            (join + GROUP BY)
-- ============================================================
SELECT c.difficulty, c.name AS category, string_agg(w.text, ', ') AS words
FROM category c
JOIN word w ON w.category_id = c.category_id
WHERE c.puzzle_id = :p
GROUP BY c.difficulty, c.name
ORDER BY c.difficulty;


-- ============================================================
-- Q2 ★ Which group to guess FIRST            (aggregation + ranking)
--     = the group whose words most strongly signal it.
-- ============================================================
SELECT c.name AS category, c.difficulty,
       ROUND(AVG(a.confidence),3) AS group_conf
FROM category c
JOIN word w        ON w.category_id = c.category_id
JOIN association a ON a.word_id = w.word_id AND a.category_id = c.category_id
WHERE c.puzzle_id = :p
GROUP BY c.name, c.difficulty
ORDER BY group_conf DESC;      -- guess the most confident group first


-- ============================================================
-- Q3  Trap / red-herring finder              (window function + CASE)
--     The solver's single best guess per word vs. its TRUE group.
-- ============================================================
WITH best AS (
  SELECT a.word_id, a.category_id, a.confidence,
         ROW_NUMBER() OVER (PARTITION BY a.word_id ORDER BY a.confidence DESC) AS rn
  FROM association a
)
SELECT w.text,
       tc.name AS true_group,
       bc.name AS solver_guess,
       ROUND(b.confidence,2) AS conf,
       CASE WHEN w.category_id <> b.category_id THEN 'TRAP' ELSE 'ok' END AS flag
FROM word w
JOIN best b      ON b.word_id = w.word_id AND b.rn = 1
JOIN category tc ON tc.category_id = w.category_id
JOIN category bc ON bc.category_id = b.category_id
WHERE tc.puzzle_id = :p
ORDER BY flag DESC, w.text;     -- traps first


-- ============================================================
-- Q4  Words that signal MORE THAN ONE group  (HAVING COUNT)
--     = the genuinely ambiguous words in the puzzle.
-- ============================================================
SELECT w.text, COUNT(*) AS signals
FROM association a
JOIN word w     ON w.word_id = a.word_id
JOIN category c ON c.category_id = a.category_id
WHERE c.puzzle_id = :p AND a.confidence >= 0.40
GROUP BY w.text
HAVING COUNT(*) > 1
ORDER BY signals DESC, w.text;


-- ============================================================
-- Q5  RANGE query: only the STRONG signals    (confidence range)
-- ============================================================
SELECT w.text, c.name AS category, a.confidence
FROM association a
JOIN word w     ON w.word_id = a.word_id
JOIN category c ON c.category_id = a.category_id
WHERE c.puzzle_id = :p
  AND a.confidence BETWEEN 0.70 AND 1.00     -- the range condition
ORDER BY a.confidence DESC;


-- ============================================================
-- Q6  Difficulty analysis across ALL puzzles  (aggregation)
-- ============================================================
SELECT c.difficulty,
       COUNT(DISTINCT c.puzzle_id) AS puzzles,
       COUNT(*) AS categories
FROM category c
GROUP BY c.difficulty
ORDER BY c.difficulty;
