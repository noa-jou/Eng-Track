CREATE TABLE cards (
    id INTEGER PRIMARY KEY,
    spelling TEXT NOT NULL COLLATE NOCASE UNIQUE
        CHECK (spelling <> '' AND spelling = trim(spelling)),
    pre_quiz_hint TEXT NOT NULL CHECK (trim(pre_quiz_hint) <> ''),
    post_answer_hint TEXT CHECK (trim(post_answer_hint) <> ''),
    level INTEGER NOT NULL CHECK (level IN (1, 2, 3)),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE related_words (
    card_id INTEGER NOT NULL REFERENCES cards(id) ON DELETE CASCADE,
    related_card_id INTEGER REFERENCES cards(id) ON DELETE CASCADE,
    related_spelling TEXT COLLATE NOCASE
        CHECK (related_spelling <> '' AND related_spelling = trim(related_spelling)),

    CHECK ((related_card_id IS NULL) <> (related_spelling IS NULL)),
    CHECK (card_id <> related_card_id)
);

CREATE TABLE quizzes (
    id INTEGER PRIMARY KEY,
    started_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    source_quiz_id INTEGER REFERENCES quizzes(id)
);

CREATE TABLE quiz_items (
    quiz_id INTEGER NOT NULL REFERENCES quizzes(id) ON DELETE CASCADE,
    card_id INTEGER REFERENCES cards(id) ON DELETE SET NULL,
    spelling_at_start TEXT NOT NULL COLLATE NOCASE,
    result INTEGER CHECK (result IN (0, 1)),

    PRIMARY KEY (quiz_id, spelling_at_start)
);

-- A and B share one link, whichever card the learner entered it from.
CREATE UNIQUE INDEX unique_card_pair
ON related_words (min(card_id, related_card_id), max(card_id, related_card_id))
WHERE related_card_id IS NOT NULL;

CREATE UNIQUE INDEX unique_text_per_card
ON related_words (card_id, related_spelling)
WHERE related_spelling IS NOT NULL;

-- Show linked cards from either end, and include spellings without cards.
CREATE VIEW card_related_words AS
SELECT r.card_id, c.id AS related_card_id, c.spelling
FROM related_words AS r
JOIN cards AS c ON c.id = r.related_card_id

UNION ALL

SELECT r.related_card_id, c.id, c.spelling
FROM related_words AS r
JOIN cards AS c ON c.id = r.card_id
WHERE r.related_card_id IS NOT NULL

UNION ALL

SELECT card_id, NULL, related_spelling
FROM related_words
WHERE related_spelling IS NOT NULL;

-- The learner enters a related spelling. Link it if its card already exists.
CREATE TRIGGER resolve_new_relation
AFTER INSERT ON related_words
WHEN NEW.related_spelling IS NOT NULL
BEGIN
    UPDATE related_words
    SET related_card_id = (
            SELECT id FROM cards WHERE spelling = NEW.related_spelling
        ),
        related_spelling = NULL
    WHERE rowid = NEW.rowid
      AND EXISTS (
          SELECT 1 FROM cards WHERE spelling = NEW.related_spelling
      );
END;

-- A card is created later. Resolve every existing mention, including a single one.
CREATE TRIGGER resolve_new_card
AFTER INSERT ON cards
BEGIN
    UPDATE related_words
    SET related_card_id = NEW.id, related_spelling = NULL
    WHERE related_spelling = NEW.spelling;
END;

-- Correcting a card's spelling can also match an existing text reference.
CREATE TRIGGER resolve_renamed_card
AFTER UPDATE OF spelling ON cards
BEGIN
    -- Remove text references that would become duplicate links or self-links.
    DELETE FROM related_words
    WHERE related_spelling = NEW.spelling
      AND (
          card_id = NEW.id OR card_id IN (
              SELECT related_card_id
              FROM card_related_words
              WHERE card_id = NEW.id AND related_card_id IS NOT NULL
          )
      );

    UPDATE related_words
    SET related_card_id = NEW.id, related_spelling = NULL
    WHERE related_spelling = NEW.spelling;
END;

-- Preserve the deleted spelling on each surviving card.
CREATE TRIGGER preserve_related_spelling
BEFORE DELETE ON cards
BEGIN
    UPDATE related_words
    SET card_id = CASE
            WHEN card_id = OLD.id THEN related_card_id
            ELSE card_id
        END,
        related_card_id = NULL,
        related_spelling = OLD.spelling
    WHERE related_card_id = OLD.id
       OR (card_id = OLD.id AND related_card_id IS NOT NULL);
END;

