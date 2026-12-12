CREATE TABLE IF NOT EXISTS mail (
    id INTEGER PRIMARY KEY,
    sender TEXT NOT NULL,
    ref TEXT NOT NULL,
    subject TEXT NOT NULL,
    executor TEXT NOT NULL,
    due TEXT NOT NULL,
    reply TEXT,
    UNIQUE(sender, ref)
);
