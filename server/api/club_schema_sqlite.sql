-- SQLite copy of club_schema.sql, added in 2026 so the demo runs without PostgreSQL.
-- Same columns and the same four demo clubs.
DROP TABLE IF EXISTS clubs;

CREATE TABLE clubs (
    id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    name VARCHAR(30),
    city VARCHAR(30),
    genre VARCHAR(30),
    occupancy INT NOT NULL DEFAULT 0,
    max_occ INT NOT NULL,
    thres_occ INT NOT NULL DEFAULT 0
);

INSERT INTO clubs (name, city, genre, max_occ, thres_occ) VALUES
        ('Club Arcane','Washington D.C', 'Hip-Hop', 100, 70),
        ('Club Underground','New York City', 'NY Drill', 50, 30),
        ('Club Soda', 'Tennessee','Country', 20, 12 ),
        ('Studio 52', 'Detroit', 'Rap', 52, 32);
