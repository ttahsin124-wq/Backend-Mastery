"""Lesson 48: 200 schools in shared tables. The database itself stops mixing them."""

import sqlite3

db = sqlite3.connect(":memory:")
db.execute("PRAGMA foreign_keys = ON")
db.executescript("""
CREATE TABLE schools (id INTEGER PRIMARY KEY, name TEXT NOT NULL);

CREATE TABLE students (
    school_id INTEGER NOT NULL REFERENCES schools(id),
    id        INTEGER NOT NULL,
    roll      TEXT NOT NULL,
    full_name TEXT NOT NULL,
    PRIMARY KEY (school_id, id),
    UNIQUE (school_id, roll)              -- roll 7 may exist in every school
);
CREATE TABLE classes (
    school_id INTEGER NOT NULL REFERENCES schools(id),
    id        INTEGER NOT NULL,
    name      TEXT NOT NULL,
    PRIMARY KEY (school_id, id)
);
CREATE TABLE attendance (
    school_id  INTEGER NOT NULL,
    class_id   INTEGER NOT NULL,
    student_id INTEGER NOT NULL,
    day        TEXT NOT NULL,
    status     TEXT NOT NULL CHECK (status IN ('present', 'absent', 'late')),
    PRIMARY KEY (school_id, class_id, student_id, day),   -- once per day, also for a double click
    -- The school is part of the foreign key: a student of another school is impossible.
    FOREIGN KEY (school_id, class_id)   REFERENCES classes (school_id, id),
    FOREIGN KEY (school_id, student_id) REFERENCES students (school_id, id)
);
CREATE TABLE fees (
    school_id  INTEGER NOT NULL,
    student_id INTEGER NOT NULL,
    month      TEXT NOT NULL,             -- '2026-01'
    amount     INTEGER NOT NULL CHECK (amount > 0),       -- paisa
    paid_at    TEXT,
    PRIMARY KEY (school_id, student_id, month),           -- never charged twice
    FOREIGN KEY (school_id, student_id) REFERENCES students (school_id, id)
);
INSERT INTO schools VALUES (1, 'Dhaka School'), (2, 'Sylhet School');
INSERT INTO students VALUES (1, 1, '7', 'Nadia'), (2, 2, '7', 'Karim');
INSERT INTO classes VALUES (1, 1, 'Maths');
INSERT INTO attendance VALUES (1, 1, 1, '2026-01-10', 'present');
INSERT INTO fees VALUES (1, 1, '2026-01', 150000, NULL);
""")

for problem, sql in {
    "same roll twice": "INSERT INTO students VALUES (1, 3, '7', 'Copy')",
    "student of another school": "INSERT INTO attendance VALUES (1, 1, 2, '2026-01-10', 'late')",
    "attendance twice": "INSERT INTO attendance VALUES (1, 1, 1, '2026-01-10', 'absent')",
    "fee twice": "INSERT INTO fees VALUES (1, 1, '2026-01', 150000, NULL)",
}.items():
    try:
        db.execute(sql)
        raise AssertionError(problem)
    except sqlite3.IntegrityError:
        print("impossible:", problem)
db.close()
# In PostgreSQL, add row-level security on every table that has a school_id.
