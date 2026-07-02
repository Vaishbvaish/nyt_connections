-- ============================================================
-- EVAC X · NYT Connections — Benchmarking the FK indexes (PostgreSQL)
-- Shows the association/word/category indexes turn the solver's
-- joins from Seq Scans into Index Scans.
-- ============================================================
\set p 2

-- WITH the indexes (default) — run the star solver query:
EXPLAIN ANALYZE
SELECT c.name, c.difficulty, ROUND(AVG(a.confidence),3) AS group_conf
FROM category c
JOIN word w        ON w.category_id = c.category_id
JOIN association a ON a.word_id = w.word_id AND a.category_id = c.category_id
WHERE c.puzzle_id = :p
GROUP BY c.name, c.difficulty
ORDER BY group_conf DESC;

-- Now drop an index, re-run the EXPLAIN ANALYZE above, and compare:
--   DROP INDEX idx_assoc_word;
--   (re-run)  -> the join now shows  Seq Scan on association
--   CREATE INDEX idx_assoc_word ON association(word_id);
--
-- Slide takeaway:
--   The solver joins association -> word -> category for every puzzle.
--   FK-column indexes keep each lookup at O(log n) instead of scanning
--   the whole table, which matters as the puzzle archive grows.
