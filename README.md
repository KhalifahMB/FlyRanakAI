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
