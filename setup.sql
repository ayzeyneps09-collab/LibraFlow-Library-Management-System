-- ============================================================
--  LibraFlow — Library Management System
--  MySQL Setup Script
--  Run this once before starting the Flask app
-- ============================================================

CREATE DATABASE IF NOT EXISTS library_db;
USE library_db;

-- ─── BOOKS ──────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS books (
    isbn              VARCHAR(20)  PRIMARY KEY,
    title             VARCHAR(200) NOT NULL,
    author            VARCHAR(150) NOT NULL,
    genre             VARCHAR(50)  NOT NULL,
    total_copies      INT          NOT NULL DEFAULT 1,
    available_copies  INT          NOT NULL DEFAULT 1
);

-- ─── MEMBERS ────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS members (
    member_id  VARCHAR(10)  PRIMARY KEY,
    name       VARCHAR(150) NOT NULL,
    email      VARCHAR(150) NOT NULL UNIQUE,
    phone      VARCHAR(30)
);

-- ─── LOANS ──────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS loans (
    loan_id      INT          PRIMARY KEY AUTO_INCREMENT,
    member_id    VARCHAR(10)  NOT NULL,
    isbn         VARCHAR(20)  NOT NULL,
    borrow_date  DATE         NOT NULL,
    due_date     DATE         NOT NULL,
    return_date  DATE         DEFAULT NULL,
    status       ENUM('Borrowed','Returned','Overdue') DEFAULT 'Borrowed',
    FOREIGN KEY (member_id) REFERENCES members(member_id),
    FOREIGN KEY (isbn)      REFERENCES books(isbn)
);

-- ─── SAMPLE DATA ────────────────────────────────────────────
INSERT IGNORE INTO books VALUES
('978-0-06-112008-4', 'To Kill a Mockingbird', 'Harper Lee',          'Fiction',     3, 3),
('978-0-7432-7356-5', '1984',                  'George Orwell',       'Fiction',     2, 2),
('978-0-14-028329-7', 'The Great Gatsby',      'F. Scott Fitzgerald', 'Literature',  4, 4),
('978-0-06-093546-9', 'A Brief History of Time','Stephen Hawking',    'Science',     2, 2),
('978-1-59184-514-5', 'Sapiens',               'Yuval Noah Harari',   'History',     3, 3),
('978-0-20-113822-0', 'The Pragmatic Programmer','David Thomas',      'Technology',  2, 2);

INSERT IGNORE INTO members VALUES
('M001', 'Alice Johnson', 'alice@email.com', '+1 555-0101'),
('M002', 'Bob Martinez',  'bob@email.com',   '+1 555-0102'),
('M003', 'Carol Williams','carol@email.com', '+1 555-0103');
