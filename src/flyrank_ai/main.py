from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field


# ==========================================
# 1. SCHEMAS (Pydantic Models)
# ==========================================

class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=100, description="Task title")
    done: bool = Field(default=False, description="Task status")


class TaskCreate(TaskBase):
    """Schema for creating a task."""
    pass


class TaskUpdate(BaseModel):
    """Schema for updating a task. All fields optional for partial updates."""
    title: Optional[str] = Field(None, min_length=1, max_length=100)
    done: Optional[bool] = None


class TaskResponse(TaskBase):
    """Schema for task response including generated ID."""
    id: int


class TaskStats(BaseModel):
    """Schema for tasks summary statistics."""
    total: int
    open: int
    done: int


class MessageResponse(BaseModel):
    """Schema for generic message responses."""
    message: str


class RootResponse(BaseModel):
    """Schema for root endpoint response."""
    name: str
    version: str
    endpoints: List[str]


class HealthResponse(BaseModel):
    """Schema for health status endpoint."""
    status: str


# ==========================================
# 2. STATE MANAGER (Repository Pattern)
# ==========================================

class TaskRepository:
    """Dedicated repository handling in-memory task persistence with O(1) key lookups."""

    def __init__(self) -> None:
        self._tasks: Dict[int, TaskResponse] = {}
        self._next_id: int = 1
        self.reset()

    def reset(self) -> None:
        """Restores repository state to the initial 3 tasks and resets ID counter."""
        self._tasks.clear()
        initial_tasks = [
            {"title": "Buy milk", "done": False},
            {"title": "Clean room", "done": True},
            {"title": "Study backend", "done": False},
        ]
        self._next_id = 1
        for data in initial_tasks:
            self._tasks[self._next_id] = TaskResponse(id=self._next_id, **data)
            self._next_id += 1

    def get_all(
        self, search: Optional[str] = None, done: Optional[bool] = None
    ) -> List[TaskResponse]:
        """Returns a filtered copy of tasks without mutating state."""
        results = list(self._tasks.values())

        if search is not None:
            query = search.strip().lower()
            results = [task for task in results if query in task.title.lower()]

        if done is not None:
            results = [task for task in results if task.done == done]

        return results

    def get_by_id(self, task_id: int) -> Optional[TaskResponse]:
        """O(1) fetch by ID."""
        return self._tasks.get(task_id)

    def create(self, task_data: TaskCreate) -> TaskResponse:
        """Creates a task with auto-incremented ID."""
        new_task = TaskResponse(id=self._next_id, **task_data.model_dump())
        self._tasks[self._next_id] = new_task
        self._next_id += 1
        return new_task

    def update(self, task_id: int, task_data: TaskUpdate) -> Optional[TaskResponse]:
        """Partially updates task fields if present."""
        existing = self._tasks.get(task_id)
        if not existing:
            return None

        # Exclude unsupplied fields to retain existing state
        update_dict = task_data.model_dump(exclude_unset=True)
        updated_task = existing.model_copy(update=update_dict)
        self._tasks[task_id] = updated_task
        return updated_task

    def delete(self, task_id: int) -> bool:
        """O(1) deletion. Returns True if task existed and was removed."""
        if task_id in self._tasks:
            del self._tasks[task_id]
            return True
        return False

    def get_stats(self) -> TaskStats:
        """Calculates current task aggregate stats."""
        total = len(self._tasks)
        done_count = sum(1 for task in self._tasks.values() if task.done)
        open_count = total - done_count
        return TaskStats(total=total, open=open_count, done=done_count)


# Global state instance
task_repo = TaskRepository()


# ==========================================
# 3. FASTAPI APPLICATION & ROUTES
# ==========================================

app = FastAPI(
    title="Task API",
    version="1.0",
    description="Production-ready FastAPI backend for task CRUD operations.",
)


@app.get(
    "/",
    response_model=RootResponse,
    status_code=status.HTTP_200_OK,
    summary="Root Endpoint",
    description="Returns metadata about the API.",
)
def get_root():
    return RootResponse(
        name="Task API",
        version="1.0",
        endpoints=["/tasks", "/tasks/{id}", "/stats", "/reset", "/health"],
    )


@app.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Health Check",
    description="Service health probe endpoint.",
)
def get_health():
    return HealthResponse(status="ok")


@app.get(
    "/stats",
    response_model=TaskStats,
    status_code=status.HTTP_200_OK,
    summary="Get Statistics",
    description="Retrieves aggregate task counts (total, open, done).",
)
def get_stats():
    return task_repo.get_stats()


@app.post(
    "/reset",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Reset State",
    description="Restores the dataset back to initial 3 tasks and resets auto-increment ID.",
)
def reset_tasks():
    task_repo.reset()
    return MessageResponse(message="Tasks restored to initial state.")


@app.get(
    "/tasks",
    response_model=List[TaskResponse],
    status_code=status.HTTP_200_OK,
    summary="List All Tasks",
    description="Fetch tasks with optional case-insensitive title search and completion status filters.",
)
def get_tasks(
    search: Optional[str] = Query(None, description="Filter tasks containing search phrase"),
    done: Optional[bool] = Query(None, description="Filter tasks by done status"),
):
    return task_repo.get_all(search=search, done=done)


@app.get(
    "/tasks/{task_id}",
    response_model=TaskResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Task by ID",
    description="Fetch a single task record by its unique integer ID.",
)
def get_task(task_id: int):
    task = task_repo.get_by_id(task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )
    return task


@app.post(
    "/tasks",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create Task",
    description="Create a new task record with validated title and default/provided status.",
)
def create_task(task_in: TaskCreate):
    return task_repo.create(task_in)


@app.put(
    "/tasks/{task_id}",
    response_model=TaskResponse,
    status_code=status.HTTP_200_OK,
    summary="Update Task",
    description="Partially update title and/or done status of an existing task.",
)
def update_task(task_id: int, task_in: TaskUpdate):
    updated = task_repo.update(task_id, task_in)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )
    return updated


@app.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete Task",
    description="Remove a task record by ID.",
)
def delete_task(task_id: int):
    deleted = task_repo.delete(task_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )
    return None