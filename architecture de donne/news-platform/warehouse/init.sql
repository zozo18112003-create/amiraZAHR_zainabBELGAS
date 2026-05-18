CREATE TABLE IF NOT EXISTS articles (
    id SERIAL PRIMARY KEY,
    title TEXT,
    content TEXT,
    author VARCHAR(200),
    source VARCHAR(100),
    url TEXT UNIQUE,
    category VARCHAR(100),
    language VARCHAR(10),
    scraped_at TIMESTAMP DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS articles_par_source (
    source VARCHAR(100),
    count INTEGER,
    date DATE,
    PRIMARY KEY (source, date)
);
CREATE TABLE IF NOT EXISTS top_keywords (
    keyword VARCHAR(200),
    frequency INTEGER,
    date DATE,
    PRIMARY KEY (keyword, date)
);
