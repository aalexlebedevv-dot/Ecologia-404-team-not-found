from fastapi import FastAPI

app = FastAPI(title="ЭкоПорт")


@app.get("/ping")
def ping():
    return {"status": "ok"}
