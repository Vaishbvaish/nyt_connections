-- EVAC X · NYT Connections solver — schema (PostgreSQL, 3NF)
DROP TABLE IF EXISTS association CASCADE;
DROP TABLE IF EXISTS word        CASCADE;
DROP TABLE IF EXISTS category    CASCADE;
DROP TABLE IF EXISTS puzzle      CASCADE;

CREATE TABLE puzzle (
    puzzle_id   INT PRIMARY KEY,
    puzzle_date DATE NOT NULL,
    title       VARCHAR(60) NOT NULL);

CREATE TABLE category (
    category_id INT PRIMARY KEY,
    puzzle_id   INT NOT NULL REFERENCES puzzle(puzzle_id),
    name        VARCHAR(60) NOT NULL,
    difficulty  INT NOT NULL CHECK (difficulty BETWEEN 1 AND 4));  -- 1=yellow..4=purple

-- A word belongs to exactly ONE (true) category. No puzzle_id here:
-- it is transitively dependent via category_id -> puzzle_id (3NF).
CREATE TABLE word (
    word_id     INT PRIMARY KEY,
    text        VARCHAR(40) NOT NULL,
    category_id INT NOT NULL REFERENCES category(category_id));

-- Solver knowledge: how strongly a word SIGNALS a category (0..1).
-- Includes the true category (high) AND red-herring links (M:N).
CREATE TABLE association (
    word_id     INT NOT NULL REFERENCES word(word_id),
    category_id INT NOT NULL REFERENCES category(category_id),
    confidence  NUMERIC(3,2) NOT NULL CHECK (confidence BETWEEN 0 AND 1),
    PRIMARY KEY (word_id, category_id));

CREATE INDEX idx_cat_puzzle ON category(puzzle_id);
CREATE INDEX idx_word_cat   ON word(category_id);
CREATE INDEX idx_assoc_word ON association(word_id);
CREATE INDEX idx_assoc_cat  ON association(category_id);
