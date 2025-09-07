-- Seed: 建立/更新 administrator 使用者（密碼 22222222）並初始化 RBAC
-- 可重覆執行（idempotent）

-- === 1) 建/更新使用者 administrator（PBKDF2-HMAC-SHA256；iters=200000；status=1） ===
-- 若已存在則更新密碼；若不存在則插入
UPDATE users
SET
  password_hash = X'b1d5631b8f3822b8f6e548e74ea737329a5e4656474d85941faf2f79f3257bea',
  password_salt = X'59e4e9d5768099547054c95d5b87e41f1503c32c241672b9417164b3de469374',
  password_iters = 200000,
  status = 1
WHERE username = 'administrator';

INSERT INTO users (username, email, phone, password_hash, password_salt, password_iters, status)
SELECT 'administrator', NULL, NULL,
       X'b1d5631b8f3822b8f6e548e74ea737329a5e4656474d85941faf2f79f3257bea',
       X'59e4e9d5768099547054c95d5b87e41f1503c32c241672b9417164b3de469374',
       200000, 1
WHERE NOT EXISTS (SELECT 1 FROM users WHERE username = 'administrator');

-- === 2) 確保 RBAC 基礎存在：permissions / roles / role_permissions ===
INSERT IGNORE INTO permissions (code, name, description)
VALUES ('rbac.admin', 'RBAC 管理', '系統 RBAC 管理權限');

INSERT IGNORE INTO roles (code, name, description, status)
VALUES ('admin', '管理者', '系統管理者', 1);

INSERT IGNORE INTO role_permissions (role_id, permission_id)
SELECT r.id, p.id
FROM roles r
JOIN permissions p ON p.code = 'rbac.admin'
WHERE r.code = 'admin';

-- === 3) 指派 administrator → admin 角色 ===
INSERT IGNORE INTO user_roles (user_id, role_id)
SELECT u.id, r.id
FROM users u
JOIN roles r ON r.code = 'admin'
WHERE u.username = 'administrator';
