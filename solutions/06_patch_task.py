"""Lesson 06: PATCH /tasks/{task_id} marks a task as done."""

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from pydantic import BaseModel

app = FastAPI()


class Task(BaseModel):
    id: int
    title: str
    done: bool = False


class TaskPatch(BaseModel):
    done: bool


TASKS = {1: Task(id=1, title="Learn HTTP")}


@app.patch("/tasks/{task_id}")
def change_task(task_id: int, data: TaskPatch) -> Task:
    if task_id not in TASKS:
        raise HTTPException(404, "Task not found")
    TASKS[task_id].done = data.done
    return TASKS[task_id]


client = TestClient(app)
assert client.patch("/tasks/1", json={"done": True}).json()["done"] is True
assert client.patch("/tasks/99", json={"done": True}).status_code == 404
assert client.patch("/tasks/1", json={}).status_code == 422
print("PATCH works")
