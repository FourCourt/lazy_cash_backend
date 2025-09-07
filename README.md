# LAZY CASE API

FastAPI + SQLAlchemy 2.x + MySQL (PyMySQL)  
Python 3.11 · Uvicorn · Conda (`fastapi_env`)

---

## 技術環境
- Python 3.11
- FastAPI
- SQLAlchemy 2.x（`select()` + `Session.execute()` 新風格）
- MySQL（`pymysql`）
- Uvicorn
- 其餘：`python-dotenv`, `email-validator`, （選用）`alembic`
- 作業系統：Windows（**所有指令為 CMD 語法**；行續接用 `^`）

> **啟動入口**：`uvicorn app.services.main:app --reload`

---

## 專案結構（重點目錄）
```
app/
  core/          # config.py, database.py, security.py, session.py
  deps/          # db.py, auth.py
  models/        # user.py, rbac.py
  repositories/  # user_repository.py, rbac_repository.py
  routers/       # users.py (提供 /auth/*), health.py, rbac.py
  schemas/       # user.py, auth.py, rbac.py
  services/      # auth_service.py, mailer.py(可選), main.py
  migrations/    # 001_init_up.sql / 001_init_down.sql, 002_rbac_up.sql / 002_rbac_down.sql
  seeds/         # 000_admin_user_and_rbac.sql（administrator + RBAC）
  scripts/       # rollback.py（依 schema_version 回滾）
```

---

## 安裝與啟動（Windows / Conda）
```bat
conda create -n fastapi_env python=3.11 -y
conda activate fastapi_env
pip install -r requirements.txt
uvicorn app.services.main:app --reload
```

`requirements.txt`（至少）
```
fastapi
uvicorn[standard]
sqlalchemy
pymysql
python-dotenv
email-validator
alembic
```

---

## .env 設定（範例）
```
# Database
DATABASE_URL=mysql+pymysql://lazy_user:Lazy!1234@127.0.0.1:3306/lazy_cash?charset=utf8mb4

# App / Cookies / Session
APP_SECRET=change_me_to_high_entropy_string
COOKIE_NAME=lazycase_session
COOKIE_DOMAIN=                 # 開發建議留空（host-only cookie）
COOKIE_SECURE=false            # 正式環境請改 true
COOKIE_SAMESITE=lax            # 跨網域用 none + secure
SESSION_TTL_DAYS=7
CORS_ALLOW_ORIGINS=["http://localhost:3000"]  # 改成前端實際網域

# 安全策略
FAILED_LOGIN_LOCK_THRESHOLD=5
RESET_TOKEN_TTL_MINUTES=30
EXPOSE_RESET_TOKEN_IN_RESPONSE=true           # 開發可回 token；正式請關閉
RESET_LINK_BASE=https://front/reset-password  # 正式寄信用

# SMTP（可選）
SMTP_HOST=
SMTP_PORT=587
SMTP_USER=
SMTP_PASSWORD=
SMTP_FROM=noreply@example.com
SMTP_TLS=true
```

> **Cookie 注意**：開發時 `COOKIE_DOMAIN` 建議留空，且整個流程**都用同一主機名**（例如都用 `http://localhost:8000`；不要和 `127.0.0.1` 混用）。

---

## 建表（Migrations）
> 皆為 **可重覆執行** 的 `_up.sql`（`IF NOT EXISTS`），多次執行不會壞。  
> `002_rbac_up.sql` 末尾會寫入 `schema_version`（供 rollback 使用）。

```bat
mysql -u lazy_user -pLazy!1234 -h 127.0.0.1 -D lazy_cash < app\migrations\001_init_up.sql
mysql -u lazy_user -pLazy!1234 -h 127.0.0.1 -D lazy_cash < app\migrations\002_rbac_up.sql
```

---

## 回滾（Rollback 最新一版）
`app\scripts\rollback.py` 會讀取 `schema_version` 最新一筆，套用對應的 `*_down.sql`，最後刪除該版本紀錄。  
（腳本會自動建立 `schema_version` 表，以避免首次回滾報錯）

```bat
set DB_HOST=127.0.0.1
set DB_PORT=3306
set DB_USER=lazy_user
set DB_PASS=Lazy!1234
set DB_NAME=lazy_cash
python app\scripts\rollback.py
```

> 若顯示 `nothing to rollback`，代表尚未把版本寫入 `schema_version`；請先執行對應的 `_up.sql`。

---

## 種子（Seeds）
預設種子：建立 **administrator** / 密碼 **22222222**，並初始化 RBAC（`rbac.admin` 權限、`admin` 角色、綁定與指派）。  
此檔可重覆執行（idempotent）。

```bat
mysql -u lazy_user -pLazy!1234 -h 127.0.0.1 -D lazy_cash < app\seeds\000_admin_user_and_rbac.sql
```

---

## 啟動與健康檢查
```bat
uvicorn app.services.main:app --reload
```

```bat
curl -v http://localhost:8000/health
curl -v http://localhost:8000/health/db
```

---

## 認證 API（/auth/*）快速測試（Windows CMD）

### 註冊
```bat
curl -v -X POST http://localhost:8000/auth/register ^
  -H "Content-Type: application/json" ^
  --data "{\"username\":\"user1\",\"email\":\"user1@example.com\",\"phone\":\"0912345678\",\"password\":\"P@ssw0rd!\"}"
```
- 回應：`201 Created`；或 `409`：`USERNAME_TAKEN` / `EMAIL_TAKEN` / `PHONE_TAKEN`

### 登入（會 Set-Cookie）
```bat
curl -v -X POST http://localhost:8000/auth/login ^
  -H "Content-Type: application/json" ^
  --data "{\"identifier\":\"administrator\",\"password\":\"22222222\"}" ^
  -c cookie.txt
```
- 回應：`200`；或 `401`：`INVALID_CREDENTIALS`；或 `423`：`ACCOUNT_LOCKED`

### 取得自己的資料
```bat
curl -v http://localhost:8000/auth/me -b cookie.txt
```

### 登出（清 Cookie）
```bat
curl -v -X POST http://localhost:8000/auth/logout -b cookie.txt -c cookie.txt
```

### 忘記密碼（產生 reset token；開發可能回 token）
```bat
curl -v -X POST http://localhost:8000/auth/forgot-password ^
  -H "Content-Type: application/json" ^
  --data "{\"identifier\":\"administrator\"}"
```

### 重設密碼（帶 token）
```bat
REM 將 <TOKEN> 置換成實際 token
curl -v -X POST http://localhost:8000/auth/reset-password ^
  -H "Content-Type: application/json" ^
  --data "{\"token\":\"<TOKEN>\",\"new_password\":\"NewP@ssw0rd!\"}"
```

### 變更密碼（登入狀態）
```bat
curl -v -X POST http://localhost:8000/auth/change-password ^
  -H "Content-Type: application/json" ^
  -b cookie.txt ^
  --data "{\"current_password\":\"22222222\",\"new_password\":\"NewP@ssw0rd!\"}"
```

---

## RBAC 快速開始（若不用 seeder，也可用 API 建）
> 這些路由通常受 `rbac.admin` 保護；請先用 administrator 登入或先執行種子。

### 1) 建立權限
```bat
curl -v -X POST http://localhost:8000/rbac/permissions ^
  -H "Content-Type: application/json" ^
  -b cookie.txt ^
  --data "{\"code\":\"rbac.admin\",\"name\":\"RBAC 管理\",\"description\":\"RBAC 管理權限\"}"
```

### 2) 建立角色
```bat
curl -v -X POST http://localhost:8000/rbac/roles ^
  -H "Content-Type: application/json" ^
  -b cookie.txt ^
  --data "{\"code\":\"admin\",\"name\":\"管理者\",\"description\":\"系統管理者\",\"status\":1}"
```

### 3) 角色綁定權限
```bat
curl -v -X POST http://localhost:8000/rbac/roles/bind-permissions ^
  -H "Content-Type: application/json" ^
  -b cookie.txt ^
  --data "{\"role_code\":\"admin\",\"permission_codes\":[\"rbac.admin\"]}"
```

### 4) 指派角色給使用者
```bat
curl -v -X POST http://localhost:8000/rbac/users/assign-roles ^
  -H "Content-Type: application/json" ^
  -b cookie.txt ^
  --data "{\"user_id\":1,\"role_codes\":[\"admin\"]}"
```

### 5) 查看我擁有的權限
```bat
curl -v http://localhost:8000/rbac/me/permissions -b cookie.txt
```

---

## CORS 設定（重要）
在 `app/services/main.py` 已加入：
- `allow_credentials=True`
- `allow_origins` 請設定為前端實際網域（如 `http://localhost:3000`）

```python
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings

app.add_middleware(
    CORSMiddleware,
    allow_origins=getattr(settings, "CORS_ALLOW_ORIGINS", ["http://localhost:3000"]),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 常見問題（Troubleshooting）
- **Cookie 沒送到**：請確保 `COOKIE_DOMAIN` 與你呼叫的主機名一致；開發建議 `COOKIE_DOMAIN` 留空，且全程只用 `http://localhost:8000`。  
- **`Textual SQL expression 'SELECT 1' should be text('SELECT 1')`**：在 SQLAlchemy 2.x 需使用 `from sqlalchemy import text` 並 `db.execute(text("SELECT 1"))`；或改用 ORM 版 `select()`。  
- **`schema_version` 不存在**：`rollback.py` 會自動建立；另外 `_up.sql`（如 `002_rbac_up.sql`）末尾會 `INSERT IGNORE INTO schema_version (version) VALUES ('002_rbac');`。  
- **`PERMISSION_DENIED`**：尚未指派 `rbac.admin`；請先執行 `app\seeds\000_admin_user_and_rbac.sql`，或用上面 RBAC API 流程建立與指派。  

---

## Git（建議）
請務必將 `.env` 排除在版控之外；可加入以下 `.gitignore` 片段：
```
.env
.env.*
__pycache__/
*.py[cod]
.venv/
.conda/
```

---

## 授權
Internal / Private Project.
