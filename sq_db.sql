CREATE TABLE IF NOT EXISTS feedback(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    yandex_id TEXT NOT NULL UNIQUE,
    display_name TEXT NOT NULL,
    author_avatar TEXT,
    text TEXT NOT NULL,
    created_at TEXT NOT NULL
)