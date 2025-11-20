import uvicorn
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/health")
async def health():
    return {"status": "ok"}


if __name__ == "__main__":
    print("🚀 Запускаем сервер...")
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
