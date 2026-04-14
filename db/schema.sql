-- Canonical DB schema for Deep GeneLens

CREATE TABLE IF NOT EXISTS users (
  id SERIAL PRIMARY KEY,
  email VARCHAR(320) UNIQUE NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS dna_sequences (
  id SERIAL PRIMARY KEY,
  owner_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  name VARCHAR(200),
  sequence TEXT NOT NULL,
  source_filename VARCHAR(255),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_dna_sequences_owner_id ON dna_sequences(owner_id);

CREATE TABLE IF NOT EXISTS prediction_results (
  id SERIAL PRIMARY KEY,
  owner_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  dna_id INTEGER NOT NULL REFERENCES dna_sequences(id) ON DELETE CASCADE,
  predicted_disease VARCHAR(200) NOT NULL,
  confidence DOUBLE PRECISION NOT NULL,
  model_version VARCHAR(64) NOT NULL DEFAULT 'toy-v1',
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_prediction_results_owner_id ON prediction_results(owner_id);
CREATE INDEX IF NOT EXISTS idx_prediction_results_dna_id ON prediction_results(dna_id);
