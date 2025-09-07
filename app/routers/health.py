from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.deps.db import get_db

router = APIRouter(prefix="/health", tags=["health"])

@router.get("", summary="應用程式存活檢查")
def health():
    return {"ok": True}

@router.get("/db", summary="資料庫連線檢查")
def health_db(db: Session = Depends(get_db)):
    """
    簡單查詢驗證 DB 連線
    """
    result = db.execute(text("SELECT 1"))
    _ = result.scalar_one()  # 會回傳 1，失敗會丟錯
    return {"ok": True, "db": "ok"}
