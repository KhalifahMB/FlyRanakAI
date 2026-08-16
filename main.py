from fastapi import FastAPI, HTTPException, status, Query
from pydantic import BaseModel,Field
from typing import Optional

class TaskCreate(BaseModel):
    title: str 

class TaskUpdate(BaseModel):
    title:Optional[str] =Field(None)
    done: Optional[bool]=Field(default=False)


app = FastAPI()

tasks=[
    {"id": 1, "title": "Buy milk", "done": False},
    {"id": 2, "title": "Clean room", "done": True},
    {"id": 3, "title": "Study backend", "done": False}
]

@app.get("/")
async def root():
    return { "name": "Task API", "version": "1.0", "endpoints": ["/tasks"] }

@app.get("/health")
async def health():
    return {"status":"ok"}

@app.get("/tasks")
async def get_tasks(search: Optional[str] = Query(None, description="Search tasks by title") ,done: Optional[bool] = Query(None, description="Filter tasks by done status")):
    global tasks
    if search is not None:
        tasks = [t for t in tasks if search.lower() in t["title"].lower()]
    
    if done is not None:
        tasks = [t for t in tasks if t["done"] is done]
        
    return tasks

@app.get("/tasks/{id}")    
async def get_task(id: int):
    for t in tasks:
        if t["id"] == id:
            return t
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Task {id} not found")

@app.post("/tasks", status_code=status.HTTP_201_CREATED)
async def create_task(new_task: TaskCreate):
    if not new_task.title.strip():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No task")

    try:
        new_id = max(t["id"] for t in tasks) + 1 if tasks else 1
        task={
                "id":new_id,
                "title": new_task.title,
                "done":False
            }
        tasks.append(task)
        
        return task
    except:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid task data")
    

@app.put("/tasks/{id}", status_code=status.HTTP_200_OK)
async def update_task(id: int, task_update: TaskUpdate):
    task = next((t for t in tasks if t["id"] == id), None)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": f"Task {id} not found"}
        )
    
    
    if task_update.title is not None:
        clean_title = task_update.title.strip()
        if not clean_title:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"error": "Title cannot be blank"}
            )
        task["title"] = clean_title
        
    if task_update.done is not None:
        task["done"] = task_update.done
        
    return task


@app.delete("/tasks/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(id: int):
    task = next((t for t in tasks if t["id"] == id), None)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": f"Task {id} not found"}
        )
    
    tasks.remove(task)
    return  # Returns an empty payload as per 204 requirements

@app.get("/stats", status_code=status.HTTP_200_OK)
async def get_stats():
    total = len(tasks)
    done = sum(1 for t in tasks if t["done"])
    open = total - done
    
    return {
        "total": total,
        "done": done,
        "open": open
    }

@app.get("/reset", status_code=status.HTTP_200_OK)
async def reset_tasks():
    global tasks
    tasks=[
    {"id": 1, "title": "Buy milk", "done": False},
    {"id": 2, "title": "Clean room", "done": True},
    {"id": 3, "title": "Study backend", "done": False}
]
    return {"message": "All tasks have been reset.","tasks": tasks}