-- migrations/001_init_down.sql
-- 回滾初始登入系統資料表（⚠️ 會刪資料）
-- 刪除密碼重設紀錄表
DROP TABLE IF EXISTS password_resets COMMENT '刪除：密碼重設紀錄';

-- 刪除使用者 Session 表
DROP TABLE IF EXISTS user_sessions COMMENT '刪除：使用者 Session';

-- 刪除登入事件紀錄表
DROP TABLE IF EXISTS user_login_events COMMENT '刪除：登入事件紀錄';

-- 刪除使用者主檔
DROP TABLE IF EXISTS users COMMENT '刪除：使用者主檔';