from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel
from typing import Optional

app = FastAPI(
    title="Task API",
    description="A simple to-do list API built during FlyRank Week 2. Supports full CRUD on an in-memory task list.",
    version="1.0.0"
)

class TaskCreate(BaseModel):
    title: str

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    done: Optional[bool] = None

tasks = [
    {"id": 1, "title": "Buy groceries", "done": False},
    {"id": 2, "title": "Read FastAPI docs", "done": False},
    {"id": 3, "title": "Build the CRUD API", "done": True},
]

@app.get("/", summary="API info", description="Returns the API name, version, and available endpoints.")
def read_root():
    return {
        "name": "Task API",
        "version": "1.0",
        "endpoints": ["/tasks"]
    }

@app.get("/health", summary="Health check", description="Returns ok if the server is running. Used by uptime monitors and load balancers.")
def health_check():
    return {"status": "ok"}

@app.get("/tasks", summary="List all tasks", description="Returns the full in-memory task list. Data resets on server restart — no database yet.")
def get_tasks():
    return tasks

@app.get("/tasks/{task_id}", summary="Get one task", description="Returns a single task by id. Returns 404 if no task with that id exists.")
def get_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            return task
    raise HTTPException(status_code=404, detail=f"Task {task_id} not found")

@app.post("/tasks", summary="Create a task", description="Creates a new task. Body must include a non-empty title. Returns 201 with the created task.")
def create_task(task: TaskCreate):
    if not task.title.strip():
        raise HTTPException(status_code=400, detail="Title cannot be empty")
    new_id = max(t["id"] for t in tasks) + 1 if tasks else 1
    new_task = {"id": new_id, "title": task.title.strip(), "done": False}
    tasks.append(new_task)
    return JSONResponse(content=new_task, status_code=201)

@app.put("/tasks/{task_id}", summary="Update a task", description="Updates title and/or done status of an existing task. Both fields are optional — send only what you want to change.")
def update_task(task_id: int, update: TaskUpdate):
    if update.title is not None and not update.title.strip():
        raise HTTPException(status_code=400, detail="Title cannot be empty")
    for task in tasks:
        if task["id"] == task_id:
            if update.title is not None:
                task["title"] = update.title.strip()
            if update.done is not None:
                task["done"] = update.done
            return task
    raise HTTPException(status_code=404, detail=f"Task {task_id} not found")

@app.delete("/tasks/{task_id}", summary="Delete a task", description="Removes a task by id. Returns 204 No Content on success, 404 if the id doesn't exist.")
def delete_task(task_id: int):
    for index, task in enumerate(tasks):
        if task["id"] == task_id:
            tasks.pop(index)
            return Response(status_code=204)
    raise HTTPException(status_code=404, detail=f"Task {task_id} not found")