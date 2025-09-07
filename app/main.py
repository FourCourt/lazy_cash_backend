from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import Base, engine
from app.controllers import users_controller

# 開發期自動建表；上線請改 Alembic
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Lazy Cash API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)

app.include_router(users_controller.router)

@app.get("/")
def root():
    return {"ok": True}
