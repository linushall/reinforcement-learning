from fastapi import FastAPI
from pydantic import BaseModel
from typing import List
from fastapi.middleware.cors import CORSMiddleware
import psycopg2

app = FastAPI()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development, allows all origins. Restrict in production.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PromptItem(BaseModel):
    prompt_cosine_similarity: float
    prompt: str
    ideal_input: str
    prompt_output: str

def get_db_connection():
    # FIXME move this into ENV variables or config file
    conn = psycopg2.connect(
        dbname="rl_db",
        user="rl_user",
        password="rl_password",
        host="localhost",
        port=5432
    )
    return conn

def fetch_prompts_from_db():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT prompt_cosine_similarity, prompt, ideal_input, prompt_output FROM prompts ORDER BY prompt_cosine_similarity DESC")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [
        PromptItem(
            prompt_cosine_similarity=float(row[0]),
            prompt=row[1],
            ideal_input=row[2],
            prompt_output=row[3]
        ) for row in rows
    ]

@app.get("/prompts", response_model=List[PromptItem])
def get_prompts():
    return fetch_prompts_from_db()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="127.0.0.1", port=8000, reload=True)
