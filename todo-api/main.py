from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel
from typing import Optional
import sqlite3

# ─── Database setup ──────────────────────────────────────────────────────────

def get_db():
    """Open a connection to tasks.db and return (conn, cursor)."""
    conn = sqlite3.connect("tasks.db")
    conn.row_factory = sqlite3.Row   # lets you access columns by name: row["title"]
    cursor = conn.cursor()
    return conn, cursor

def init_db():
    """Create the tasks table and seed 3 example tasks on first run only."""
    conn, cursor = get_db()

    # Create table if it doesn't already exist
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id    INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT    NOT NULL,
            done  INTEGER NOT NULL DEFAULT 0
        )
    """)

    # Seed only when the table is empty
    cursor.execute("SELECT COUNT(*) FROM tasks")
    count = cursor.fetchone()[0]

    if count == 0:
        seed_tasks = [
            ("Buy groceries",      0),
            ("Read FastAPI docs",  0),
            ("Build the CRUD API", 1),
        ]
        cursor.executemany(
            "INSERT INTO tasks (title, done) VALUES (?, ?)",
            seed_tasks
        )
        print("Seeded 3 example tasks.")
    else:
        print(f"Database already has {count} task(s) — skipping seed.")

    conn.commit()
    conn.close()

# Run once at startup
init_db()

# ─── App ──────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="Task API",
    description="A simple to-do list API built during FlyRank Week 2. Supports full CRUD — now backed by SQLite.",
    version="2.0.0"
)

class TaskCreate(BaseModel):
    title: str

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    done: Optional[bool] = None

# ─── Routes (unchanged from A1 — storage not wired yet) ───────────────────────

@app.get("/", summary="API info")
def read_root():
    return {"name": "Task API", "version": "2.0", "endpoints": ["/tasks"]}

@app.get("/health", summary="Health check")
def health_check():
    return {"status": "ok"}

@app.get("/tasks", summary="List all tasks")
def get_tasks():
    return []   # placeholder — wired to DB in Stage 1

@app.get("/tasks/{task_id}", summary="Get one task")
def get_task(task_id: int):
    return {}   # placeholder — wired to DB in Stage 1

@app.post("/tasks", summary="Create a task")
def create_task(task: TaskCreate):
    return {}   # placeholder — wired to DB in Stage 2

@app.put("/tasks/{task_id}", summary="Update a task")
def update_task(task_id: int, update: TaskUpdate):
    return {}   # placeholder — wired to DB in Stage 3

@app.delete("/tasks/{task_id}", summary="Delete a task")
def delete_task(task_id: int):
    return Response(status_code=204)   # placeholder — wired to DB in Stage 3