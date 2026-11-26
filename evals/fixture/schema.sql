CREATE TABLE IF NOT EXISTS claims (
    id TEXT PRIMARY KEY,
    opened TEXT NOT NULL,      -- ISO date
    status TEXT NOT NULL,      -- open | waiting_documents | decided
    amount TEXT NOT NULL       -- Decimal as text
);
