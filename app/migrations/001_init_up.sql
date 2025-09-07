-- migrations/001_init_up.sql
-- 初始登入系統資料表

-- 為了可重覆執行（idempotent），先 DROP 再 CREATE 的動作改為 IF NOT EXISTS + 避免衝突的索引名稱
-- ⚠️ 第一次執行前請確認資料庫已存在，並且當前連線使用的是正確資料庫 (USE your_db;)

-- migrations/001_init_up.sql
-- 初始登入系統資料表（users / user_login_events / user_sessions / password_resets）
-- 為了可重覆執行（idempotent），一律使用 IF NOT EXISTS
-- ⚠️ 執行前請確認資料庫已存在，且目前已連到正確資料庫 (USE your_db;)

CREATE TABLE IF NOT EXISTS users (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '流水號',
  username VARCHAR(50) NOT NULL COMMENT '使用者名稱（可登入帳號）',
  email VARCHAR(191) NULL COMMENT '電子郵件（可選，亦可登入）',
  phone VARCHAR(20) NULL COMMENT '手機號碼（可選，亦可登入）',
  password_hash VARBINARY(64) NOT NULL COMMENT '密碼雜湊值',
  password_salt VARBINARY(32) NOT NULL COMMENT '密碼 Salt',
  password_iters INT UNSIGNED NOT NULL COMMENT '密碼雜湊迭代次數',
  status TINYINT UNSIGNED NOT NULL DEFAULT 1 COMMENT '狀態：1=啟用, 2=鎖定, 3=待驗證, 4=停用',
  failed_login_count SMALLINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '登入失敗次數',
  last_login_at DATETIME NULL COMMENT '最後登入時間',
  last_login_ip VARBINARY(16) NULL COMMENT '最後登入 IP（IPv4/IPv6 packed）',
  mfa_enabled TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否啟用多因子驗證',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '建立時間',
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新時間',
  UNIQUE KEY uk_users_username (username),
  UNIQUE KEY uk_users_email (email),
  UNIQUE KEY uk_users_phone (phone),
  KEY idx_users_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='使用者主檔';

CREATE TABLE IF NOT EXISTS user_login_events (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '流水號',
  user_id BIGINT UNSIGNED NOT NULL COMMENT '對應使用者 ID',
  succeeded TINYINT(1) NOT NULL COMMENT '是否成功：1=成功, 0=失敗',
  reason TINYINT UNSIGNED NOT NULL COMMENT '原因碼：1=成功, 2=密碼錯誤, 3=帳號鎖定, 4=帳號不存在, 5=MFA 失敗',
  ip VARBINARY(16) NULL COMMENT '來源 IP（IPv4/IPv6 packed）',
  user_agent VARCHAR(255) NULL COMMENT '瀏覽器 UA',
  occurred_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '事件發生時間',
  KEY idx_ule_userid_time (user_id, occurred_at),
  KEY idx_ule_time (occurred_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='登入事件紀錄';

CREATE TABLE IF NOT EXISTS user_sessions (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '流水號',
  user_id BIGINT UNSIGNED NOT NULL COMMENT '對應使用者 ID',
  session_id CHAR(64) NOT NULL COMMENT 'Session ID（隨機高熵值 HEX）',
  token_signature CHAR(64) NOT NULL COMMENT 'Session 簽名（HMAC SHA256）',
  ip VARBINARY(16) NULL COMMENT '來源 IP',
  user_agent VARCHAR(255) NULL COMMENT '瀏覽器 UA',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '建立時間',
  last_seen_at DATETIME NULL COMMENT '最後使用時間',
  revoked_at DATETIME NULL COMMENT '撤銷時間（登出/失效）',
  UNIQUE KEY uk_us_session (session_id),
  KEY idx_us_userid (user_id),
  KEY idx_us_last_seen (last_seen_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='使用者 Session';

CREATE TABLE IF NOT EXISTS password_resets (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '流水號',
  user_id BIGINT UNSIGNED NOT NULL COMMENT '對應使用者 ID',
  token_hash VARBINARY(32) NOT NULL COMMENT '重設 Token 雜湊',
  expires_at DATETIME NOT NULL COMMENT '到期時間',
  used_at DATETIME NULL COMMENT '實際使用時間',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '建立時間',
  UNIQUE KEY uk_pr_tokenhash (token_hash),
  KEY idx_pr_userid (user_id),
  KEY idx_pr_expires (expires_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='密碼重設紀錄';


-- （可選）簡單健康檢查
-- SELECT 'users' AS t, COUNT(*) c FROM users
-- UNION ALL SELECT 'user_login_events', COUNT(*) FROM user_login_events
-- UNION ALL SELECT 'user_sessions', COUNT(*) FROM user_sessions
-- UNION ALL SELECT 'password_resets', COUNT(*) FROM password_resets;
