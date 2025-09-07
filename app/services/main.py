from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routers import health, users, rbac  # ← 加入 rbac

app = FastAPI(title="LAZY CASE API")

# CORS（依專案規範：必須 allow_credentials=True；allow_origins 用前端實際網域）
app.add_middleware(
    CORSMiddleware,
    allow_origins=getattr(settings, "CORS_ALLOW_ORIGINS", ["http://localhost:3000"]),  # 你可於 .env 設定
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 掛載路由
app.include_router(health.router)
app.include_router(users.router)
app.include_router(rbac.router)  # ← 關鍵：掛上 RBAC 路由
