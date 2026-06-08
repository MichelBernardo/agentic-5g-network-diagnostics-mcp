CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS telemetry_logs (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    component VARCHAR(100) NOT NULL,
    message TEXT NOT NULL,
    metrics JSONB
);

CREATE TABLE IF NOT EXISTS policies (
    id SERIAL PRIMARY KEY,
    equipment_name VARCHAR(100) NOT NULL,
    section_title VARCHAR(150),
    content TEXT NOT NULL,
    embedding vector(1024)
);

CREATE INDEX ON policies USING hnsw (embedding vector_l2_ops);