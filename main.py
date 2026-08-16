from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

class TaskCreate(BaseModel):
    title: str 

app = FastAPI()

tasks=[
    {"id": 1, "title": "Buy milk", "done": False},
    {"id": 2, "title": "Clean room", "done": True},
    {"id": 3, "title": "Study backend", "done": False}
]

@app.get("/health")
async def health():
    return {"status":"ok"}


@app.get("/")
async def root():
    return { "name": "Task API", "version": "1.0", "endpoints": ["/tasks"] }

@app.get("/tasks")
async def get_tasks():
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
    


    