"""Your first API. Start it with:  fastapi dev example.py"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Task API", version="1.0.0")


class TaskIn(BaseModel):  # what the client sends
    title: str


class Task(TaskIn):  # what the client receives
    id: int
    done: bool = False


TASKS: dict[int, Task] = {}  # lost on restart! Real apps use a database (lesson 14)


@app.get("/tasks")
def list_tasks() -> list[Task]:
    return list(TASKS.values())


@app.post("/tasks", status_code=201)
def create_task(data: TaskIn) -> Task:
    task = Task(id=len(TASKS) + 1, title=data.title)
    TASKS[task.id] = task
    return task


@app.get("/tasks/{task_id}")
def read_task(task_id: int) -> Task:
    if task_id not in TASKS:
        raise HTTPException(status_code=404, detail="Task not found")
    return TASKS[task_id]


if __name__ == "__main__":  # runs only with `python example.py`
    from fastapi.testclient import TestClient

    client = TestClient(app)
    created = client.post("/tasks", json={"title": "Learn HTTP"})
    print(created.status_code, created.json())
    assert created.status_code == 201
    assert client.get("/tasks/1").json()["title"] == "Learn HTTP"

    wrong = client.post("/tasks", json={"name": "wrong field"})
    print(wrong.status_code, wrong.json()["detail"][0]["msg"], "-> title")
    assert wrong.status_code == 422  # we wrote no validation code for this
