CREATE DATABASE wired_db;

-- masuk ke DB dulu
-- \c wired_db

CREATE TABLE wired_articles (
    id SERIAL PRIMARY KEY,
    title TEXT,
    url TEXT,
    description TEXT,
    author TEXT,
    scraped_at TIMESTAMP
);