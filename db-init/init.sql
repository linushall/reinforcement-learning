CREATE TABLE IF NOT EXISTS prompts (
    id SERIAL PRIMARY KEY,
    prompt_cosine_similarity DECIMAL,
    prompt TEXT,
    ideal_input TEXT,
    prompt_output TEXT
);

