from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
async def health():
    return {"status":"ok"}


@app.get("/")
async def root():
    return { "name": "Task API", "version": "1.0", "endpoints": ["/tasks"] }