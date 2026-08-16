![alt text](image.png)

### Task Management API

A lightweight, high-performance in-memory CRUD REST API built with Python and FastAPI for managing a personal to-do list. 

### Features

- **Full CRUD Support**: Create, Read, Update, and Delete task records.
- **In-Memory Storage**: Zero external database dependencies; fast runtime array data structures.
- **Data Validation**: Enforced schemas using Pydantic models with empty-string edge case guards.
- **Auto-Generated Docs**: Interactive Swagger documentation interface out of the box.

### Project Setup

1. **Clone the Repository** 

```bash

git clone https://github.com/KhalifahMB/FlyRanakAI.git
cd FlyRanakAI
```

2. **Install Dependencies** 

```bash

uv pip install -r requirements.txt
```

3. **Run the Server Locally** 

```bash

uv run fastapi dev
```

The API will now be accessible at http://localhost:8000.

### API Endpoint Specification

| Method     | Endpoint      | Description                                | Expected Status                |
| :--------- | :------------ | :----------------------------------------- | :----------------------------- |
| **GET**    | `/`           | API metadata index                         | 200 OK                         |
| **GET**    | `/health`     | System health check state                  | 200 OK                         |
| **GET**    | `/tasks`      | Retrieve all tasks                         | 200 OK                         |
| **GET**    | `/tasks/{id}` | Retrieve a single task by its unique ID    | 200 OK / 404 Not Found         |
| **POST**   | `/tasks`      | Create a new task item (requires title)    | 201 Created / 400 Bad Request  |
| **PUT**    | `/tasks/{id}` | Modify task title or completion status     | 200 OK / 404 Not Found         |
| **DELETE** | `/tasks/{id}` | Purge a task record from memory completely | 204 No Content / 404 Not Found |

### Interactive Documentation

Once the server is running, visit **http://localhost:8000/docs** to view the auto-generated Swagger UI. You can test every endpoint directly inside your browser window.

### The mortality experiment

I created several tasks, then restarted the server and called GET /tasks.
All newly added tasks were lost because the data is stored in memory and Python resets to the initial state on every restart.

### AI vs ME

#### My Prompt

act as a senior python (fastapi) backend developer. you are to build a crud endpoints for managing task.

1. get all tasks with filtering/searc
2. updating task
3. creating task
4. geting a task using its id e.g (/tasks/2
5. deleting a task
6. a /stats endpoint to get statistics (total, open, done) tasks
7. /reset endpoint to restore the inital state for the tasks.

you are require to use in memory database for the tasks with 3 inital tasks. Each has an id, title and done field.
Ensure you return the appropriate status code for each response such as created, succes, not found, error etc.
make sure all field are validated, use pydantic basemodel for the tasks, creation and update, also specify the required/optional fields.
Remember the filtering using query paramerters are optional , the url format is "/tasks?search='study, done=true'". make sure to folllow best practices.
use a professional state management for tasks (a dedicated repository or State manager class).
use an int for task id,

#### What the AI Did Better

1.  **Professional State Management**: Used a `TaskRepository` class instead of a global list. This separates data logic from routes and makes the code testable/maintainable.
2.  **Pydantic Validation**: Added `min_length=1, max_length=100` and `Field(description=...)`. Used `exclude_unset=True` for PATCH so partial updates don't overwrite fields with `False` or `None`.
3.  **Correct Filtering Logic**: Filters a _copy_ of tasks instead of overwriting the global `tasks` list. Your `/tasks?search=study` would permanently delete other tasks from memory.
4.  **Response Models**: Added `response_model=TaskResponse` and `TaskStats`. This auto-validates output and generates better OpenAPI docs.
5.  **HTTP Semantics**: Used `PATCH` for partial updates instead of `PUT`. Used `status.HTTP_204_NO_CONTENT` with `return None` correctly. Used a dict keyed by `id` for O(1) lookups instead of looping lists.
6.  **Reset Implementation**: `reset()` method reuses `_get_initial_data()` so initial state is defined in 1 place, not duplicated.

#### What the AI Got Wrong or Quietly Ignored

1.  **Endpoint Path for Reset**: Prompt asked for `/reset`. AI used `/tasks/reset`.
2.  **Endpoint Path for Stats**: Prompt asked for `/stats`. AI used `/tasks/stats`.
3.  **Initial Tasks Content**: Prompt implied initial tasks should be generic. AI used different titles: "Study Python and FastAPI", "Build a CRUD API project", "Prepare for backend interview" instead of generic ones.
4.  **Health/Root Endpoints**: Prompt didn't ask for them, but AI also didn't include `/` or `/health` that you had.
5.  **Update Method**: Prompt said "updating task" but didn't specify PUT vs PATCH. AI chose PATCH which is more RESTful but different from your PUT.

#### What Your Prompt Forgot to Specify

1.  **Exact Endpoint Paths**: Didn't specify if `/reset` should be `/tasks/reset` and if `/stats` should be `/tasks/stats`.
2.  **Update Method**: Didn't specify `PUT` vs `PATCH`. `PATCH` is standard for partial updates.
3.  **Content of Initial 3 Tasks**: Gave fields but not example titles/done values.
4.  **Error Response Format**: Didn't specify if errors should be `{"detail": "msg"}` or `{"error": "msg"}`.
5.  **Concurrency/Thread Safety**: Didn't mention if this needs to be safe for multiple requests. Global list vs class instance matters.
6.  **Data Persistence**: Didn't clarify that "in-memory" means data is lost on server restart.
7.  **OpenAPI Docs / Descriptions**: Didn't ask for `summary`, `description`, `response_model` for documentation.

#### Improved Prompt

Act as a senior Python FastAPI backend developer. Refactor the complete CRUD API for managing tasks using an in-memory database.

Requirements:
1.  Data Model: Use Pydantic BaseModels. Tasks have id: int, title: str, done: bool. 
    - TaskCreate: title required, min_length=1, max_length=100
    - TaskUpdate: all fields optional for partial updates
    - TaskResponse: includes id
    - TaskStats: total, open, done as ints
2.  State Management: Use a dedicated TaskRepository class to encapsulate all in-memory state. Do not use global variables in routes. Initialize with 3 tasks: 
    {"id": 1, "title": "Buy milk", "done": false}, {"id": 2, "title": "Clean room", "done": true}, {"id": 3, "title": "Study backend", "done": false}
3.  Endpoints: - GET /: root. return { "name": "Task API", "version": "1.0", "endpoints": ["/tasks"] } - GET /health: health endpoint. return {"status":"ok"}
    - GET /tasks: List all. Support optional query params ?search=<str>&done=<bool>. Do not mutate the main task list when filtering.
    - GET /tasks/{id}: Get one task by id. Return 404 if not found.
    - POST /tasks: Create task. Return 201. Auto-increment id.
    - PUT /tasks/{id}: Partially update task. Return 200. Return 404 if not found.
    - DELETE /tasks/{id}: Delete task. Return 204 No Content. Return 404 if not found.
    - GET /stats: Return stats object.
    - POST /reset: Restore to the exact 3 initial tasks above and reset id counter. Return 200 with message.
4.  Validation & Errors: Validate all inputs. Return appropriate HTTP status codes: 200, 201, 204, 400, 404. Error body format: {"detail": "message"}.
5.  Best Practices: Add response_model to all routes, use exclude_unset=True for updates, add route summary and description for OpenAPI docs. Use a dict keyed by id for O(1) access.

 Constraints
Data is in-memory only and will be lost on server restart. Code must be production-quality, typed, and follow FastAPI conventions.

Note on what changed: Added explicit repository pattern, exact initial data, correct non-mutating filtering, response_models, and clarified endpoint paths and error formats.
