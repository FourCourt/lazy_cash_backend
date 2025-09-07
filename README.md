# LAZY CASE API

Python 3.11 / FastAPI / SQLAlchemy 2.x / MySQL (PyMySQL)

## 目錄
- app/core, deps, models, repositories, routers, schemas, services
- migrations/: `001_init_*`、`002_rbac_*`
- seeds/: `000_admin_user_and_rbac.sql`
- scripts/: `app/scripts/rollback.py` (以 `schema_version` 回滾)

## 快速開始
```bash
conda activate fastapi_env
uvicorn app.services.main:app --reload
