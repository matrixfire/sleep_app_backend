# SQL Tutorial — Based on Our Sleep App Project

This guide teaches SQL using the **real tables and business logic** from our project.
Study this and you will already understand most of what the backend does under the hood.

---

## 1. Our Database Tables (Schema Overview)

```
app_user              — mobile app users (phone / WeChat login)
audio_resource        — sleep/meditation audio files
daily_quote           — one motivational quote per day
user_sleep_record     — raw sleep data uploaded from device
user_activity_record  — user sessions: sleep, nap, focus, breathe
user_audio_playback   — which audio a user played and for how long
sys_user              — admin/backend staff accounts
sys_role              — roles like "admin", "editor"
sys_permission        — fine-grained permissions like "content:manage"
sys_user_role         — links sys_user to sys_role  (many-to-many)
sys_role_perm         — links sys_role to sys_permission (many-to-many)
```

---

## 2. CREATE TABLE

```sql
CREATE TABLE app_user (
    id            BIGINT PRIMARY KEY AUTO_INCREMENT,
    mobile        VARCHAR(20)  UNIQUE,
    wechat_openid VARCHAR(100) UNIQUE,
    nickname      VARCHAR(50)  NOT NULL,
    register_time DATETIME     NOT NULL,
    device_sn     VARCHAR(50),
    device_mac    VARCHAR(50),
    avatar_url    VARCHAR(255),
    gender        VARCHAR(10),
    birthday      DATE,
    constellation VARCHAR(20)
);

CREATE TABLE audio_resource (
    id         INT PRIMARY KEY AUTO_INCREMENT,
    title      VARCHAR(100) NOT NULL,
    category   VARCHAR(20),
    scene_tags VARCHAR(100),
    cover_url  VARCHAR(255),
    audio_url  VARCHAR(255) NOT NULL,
    duration   INT
);

CREATE TABLE daily_quote (
    id           INT PRIMARY KEY AUTO_INCREMENT,
    show_date    DATE         UNIQUE NOT NULL,
    content      TEXT         NOT NULL,
    author       VARCHAR(50),
    bg_image_url VARCHAR(255) NOT NULL
);

CREATE TABLE user_sleep_record (
    id              BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id         BIGINT NOT NULL REFERENCES app_user(id),
    device_sn       VARCHAR(50) NOT NULL,
    start_time      DATETIME NOT NULL,
    end_time        DATETIME NOT NULL,
    raw_data_url    VARCHAR(1024) NOT NULL,
    analysis_result TEXT
);

CREATE TABLE user_activity_record (
    id            BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id       BIGINT NOT NULL REFERENCES app_user(id),
    activity_type VARCHAR(20) NOT NULL,
    start_time    DATETIME NOT NULL,
    end_time      DATETIME,
    duration_min  INT,
    status        SMALLINT NOT NULL
);

CREATE TABLE user_audio_playback (
    id               BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id          BIGINT NOT NULL REFERENCES app_user(id),
    audio_id         INT    NOT NULL REFERENCES audio_resource(id),
    listened_at      DATETIME NOT NULL,
    listened_seconds INT NOT NULL DEFAULT 0,
    device_sn        VARCHAR(50)
);
```


---

## 3. INSERT — Adding Data

```sql
-- Register a new app user
INSERT INTO app_user (mobile, nickname, register_time)
VALUES ('13800138000', 'SleepUser_abc123', NOW());

-- Add a new audio track
INSERT INTO audio_resource (title, category, scene_tags, audio_url, duration)
VALUES ('Ocean Waves', 'sleep', 'nap,focus', 'https://cdn.example.com/ocean.mp3', 1800);

-- Set today's daily quote
INSERT INTO daily_quote (show_date, content, author, bg_image_url)
VALUES ('2026-03-16', 'Good sleep is the foundation of a good life.', 'Unknown', 'https://cdn.example.com/bg1.jpg');

-- Record a user starting a sleep session (status=0 means in-progress)
INSERT INTO user_activity_record (user_id, activity_type, start_time, status)
VALUES (1, 'sleep', NOW(), 0);

-- Log that a user played an audio track
INSERT INTO user_audio_playback (user_id, audio_id, listened_at, listened_seconds)
VALUES (1, 3, NOW(), 420);

-- Upload a sleep record from a device
INSERT INTO user_sleep_record (user_id, device_sn, start_time, end_time, raw_data_url)
VALUES (1, 'SN-00123', '2026-03-15 23:00:00', '2026-03-16 07:00:00', 'https://cdn.example.com/raw/001.json');
```

---

## 4. SELECT — Reading Data

### 4.1 Basic SELECT

```sql
-- Get all audio resources
SELECT * FROM audio_resource;

-- Get only title and duration
SELECT title, duration FROM audio_resource;
```

### 4.2 WHERE — Filtering rows

```sql
-- Find a user by phone number (used during login)
SELECT * FROM app_user WHERE mobile = '13800138000';

-- Find a user by WeChat openid
SELECT * FROM app_user WHERE wechat_openid = 'wx_openid_abc';

-- Get all 'sleep' category audio tracks
SELECT * FROM audio_resource WHERE category = 'sleep';

-- Get today's daily quote
SELECT * FROM daily_quote WHERE show_date = CURDATE();

-- Get all in-progress activity sessions for a user
-- status=0 means in-progress
SELECT * FROM user_activity_record
WHERE user_id = 1 AND status = 0;

-- Get the most recent in-progress sleep session for a user
SELECT * FROM user_activity_record
WHERE user_id = 1 AND status = 0 AND activity_type = 'sleep'
ORDER BY start_time DESC
LIMIT 1;

-- Find audio tracks that contain the tag 'nap' in scene_tags
SELECT * FROM audio_resource
WHERE scene_tags LIKE '%nap%';
```

### 4.3 ORDER BY and LIMIT — Sorting and Pagination

```sql
-- List all users, newest first
SELECT * FROM app_user ORDER BY id DESC;

-- Pagination: page 2, 10 items per page
-- OFFSET = (page - 1) * size = (2-1)*10 = 10
SELECT * FROM app_user ORDER BY id DESC LIMIT 10 OFFSET 10;

-- List audio tracks filtered by category, page 1
SELECT * FROM audio_resource
WHERE category = 'meditation'
ORDER BY id DESC
LIMIT 10 OFFSET 0;

-- List a user's sleep records, newest first
SELECT * FROM user_sleep_record
WHERE user_id = 1
ORDER BY id DESC
LIMIT 10 OFFSET 0;

-- List a user's audio playback history
SELECT * FROM user_audio_playback
WHERE user_id = 1
ORDER BY id DESC
LIMIT 10 OFFSET 0;

-- List daily quotes sorted by date descending
SELECT * FROM daily_quote
ORDER BY show_date DESC
LIMIT 10 OFFSET 0;
```

### 4.4 COUNT — Counting rows

```sql
-- Total number of registered app users (admin dashboard stat)
SELECT COUNT(*) FROM app_user;

-- Total audio tracks in 'sleep' category
SELECT COUNT(*) FROM audio_resource WHERE category = 'sleep';

-- Total sleep records for a specific user
SELECT COUNT(*) FROM user_sleep_record WHERE user_id = 1;

-- Total playback records for a specific user
SELECT COUNT(*) FROM user_audio_playback WHERE user_id = 1;

-- Total activity records for a specific user
SELECT COUNT(*) FROM user_activity_record WHERE user_id = 1;
```

---

## 5. UPDATE — Modifying Data

```sql
-- User updates their profile
UPDATE app_user
SET nickname = 'NightOwl', gender = 'female', birthday = '1995-06-15', constellation = 'Gemini'
WHERE id = 1;

-- User finishes a sleep session (status=1 = completed)
UPDATE user_activity_record
SET status = 1, end_time = NOW(), duration_min = 480
WHERE id = 5 AND user_id = 1;

-- User terminates a session early (status=2 = terminated)
UPDATE user_activity_record
SET status = 2, end_time = NOW(), duration_min = 30
WHERE id = 5 AND user_id = 1;

-- Admin updates an audio track
UPDATE audio_resource
SET title = 'Deep Ocean Waves', duration = 2400
WHERE id = 3;

-- Admin updates a daily quote
UPDATE daily_quote
SET content = 'Rest is not idleness.', author = 'John Lubbock'
WHERE show_date = '2026-03-16';
```

---

## 6. DELETE — Removing Data

```sql
-- Admin deletes an audio track
DELETE FROM audio_resource WHERE id = 3;

-- Admin deletes a daily quote
DELETE FROM daily_quote WHERE id = 7;
```

> Always use WHERE with DELETE. Without it, you delete every row in the table.

---

## 7. JOIN — Combining Tables

### 7.1 User's playback history with audio details

```sql
SELECT
    u.nickname,
    a.title           AS audio_title,
    a.category,
    p.listened_at,
    p.listened_seconds
FROM user_audio_playback p
JOIN app_user       u ON u.id = p.user_id
JOIN audio_resource a ON a.id = p.audio_id
WHERE p.user_id = 1
ORDER BY p.listened_at DESC;
```

### 7.2 User's sleep records with their nickname

```sql
SELECT
    u.nickname,
    s.device_sn,
    s.start_time,
    s.end_time,
    s.analysis_result
FROM user_sleep_record s
JOIN app_user u ON u.id = s.user_id
WHERE s.user_id = 1;
```

### 7.3 Get all permissions for an admin user (RBAC — 4-table JOIN)

This is the exact query our backend runs to check what an admin is allowed to do.

```sql
SELECT DISTINCT p.perm_code
FROM sys_permission p
JOIN sys_role_perm  rp ON rp.perm_id  = p.id
JOIN sys_role       r  ON r.id        = rp.role_id
JOIN sys_user_role  ur ON ur.role_id  = r.id
WHERE ur.user_id = 2;
```

### 7.4 Get all roles assigned to an admin user

```sql
SELECT r.role_name, r.role_code
FROM sys_role r
JOIN sys_user_role ur ON ur.role_id = r.id
WHERE ur.user_id = 2;
```

### 7.5 Get all permissions attached to a role

```sql
SELECT p.perm_name, p.perm_code
FROM sys_permission p
JOIN sys_role_perm rp ON rp.perm_id = p.id
WHERE rp.role_id = 1;
```

---

## 8. GROUP BY + Aggregate Functions — Statistics

```sql
-- Count activity sessions today, grouped by type (admin stats dashboard)
SELECT activity_type, COUNT(*) AS usage_count
FROM user_activity_record
WHERE DATE(start_time) = CURDATE()
GROUP BY activity_type;

-- Example result:
-- activity_type | usage_count
-- sleep         | 42
-- nap           | 18
-- focus         | 31
-- breathe       | 9

-- Total seconds each user has listened to audio
SELECT user_id, SUM(listened_seconds) AS total_seconds
FROM user_audio_playback
GROUP BY user_id
ORDER BY total_seconds DESC;

-- Average sleep session duration per user (completed sessions only)
SELECT user_id, AVG(duration_min) AS avg_sleep_min
FROM user_activity_record
WHERE activity_type = 'sleep' AND status = 1
GROUP BY user_id;

-- Most played audio tracks (top 5)
SELECT audio_id, COUNT(*) AS play_count
FROM user_audio_playback
GROUP BY audio_id
ORDER BY play_count DESC
LIMIT 5;

-- Number of new users registered per day (last 7 days)
SELECT DATE(register_time) AS reg_date, COUNT(*) AS new_users
FROM app_user
WHERE register_time >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)
GROUP BY DATE(register_time)
ORDER BY reg_date DESC;
```

---

## 9. Subqueries

```sql
-- Get users who have never played any audio
SELECT * FROM app_user
WHERE id NOT IN (
    SELECT DISTINCT user_id FROM user_audio_playback
);

-- Get audio tracks that have been played at least once
SELECT * FROM audio_resource
WHERE id IN (
    SELECT DISTINCT audio_id FROM user_audio_playback
);

-- Get users who have at least one completed sleep session
SELECT * FROM app_user
WHERE id IN (
    SELECT DISTINCT user_id FROM user_activity_record
    WHERE activity_type = 'sleep' AND status = 1
);
```

---

## 10. Indexes — Why They Matter

Our models define indexes on the most-queried columns. Here is why:

```sql
-- These columns have indexes in our project:
CREATE INDEX idx_app_user_mobile        ON app_user(mobile);
CREATE INDEX idx_app_user_wechat        ON app_user(wechat_openid);
CREATE INDEX idx_audio_category         ON audio_resource(category);
CREATE INDEX idx_sleep_record_user      ON user_sleep_record(user_id);
CREATE INDEX idx_activity_user          ON user_activity_record(user_id);
CREATE INDEX idx_activity_type          ON user_activity_record(activity_type);
CREATE INDEX idx_playback_user          ON user_audio_playback(user_id);
CREATE INDEX idx_playback_audio         ON user_audio_playback(audio_id);
CREATE INDEX idx_sys_user_username      ON sys_user(username);
CREATE INDEX idx_sys_perm_code          ON sys_permission(perm_code);
```

Without indexes, every WHERE query does a full table scan (reads every row).
With indexes, the database jumps directly to the matching rows — much faster at scale.

---

## 11. Foreign Keys — Relationships Between Tables

```
app_user  <──────────────  user_sleep_record.user_id
app_user  <──────────────  user_activity_record.user_id
app_user  <──────────────  user_audio_playback.user_id
audio_resource  <────────  user_audio_playback.audio_id
sys_user  <──────────────  sys_user_role.user_id
sys_role  <──────────────  sys_user_role.role_id
sys_role  <──────────────  sys_role_perm.role_id
sys_permission  <────────  sys_role_perm.perm_id
```

A foreign key means: "this value must exist in the referenced table."
For example, you cannot insert a `user_audio_playback` row with a `user_id` that does not exist in `app_user`.

---

## 12. Transactions — All or Nothing

When our backend creates a user and assigns a role, both operations must succeed together.

```sql
BEGIN;

INSERT INTO sys_user (username, password_hash, status)
VALUES ('editor01', 'hashed_password_here', 1);

-- Assume the new user got id=5
INSERT INTO sys_user_role (user_id, role_id)
VALUES (5, 2);

COMMIT;

-- If anything fails, run ROLLBACK instead of COMMIT to undo everything:
-- ROLLBACK;
```

---

## 13. Quick Reference — Status Codes in user_activity_record

| status value | meaning           |
|:---:|:---|
| 0 | In progress (session started, not finished) |
| 1 | Completed normally |
| 2 | Terminated early by user |

```sql
-- Find all sessions that were terminated early
SELECT * FROM user_activity_record WHERE status = 2;

-- Find all currently active sessions across all users
SELECT * FROM user_activity_record WHERE status = 0;
```

---

## 14. Putting It All Together — A Real Business Scenario

**Scenario:** A user opens the app, plays a meditation audio, then starts a focus session.

```sql
-- Step 1: App looks up the user by phone
SELECT * FROM app_user WHERE mobile = '13800138000';

-- Step 2: App fetches today's daily quote
SELECT * FROM daily_quote WHERE show_date = CURDATE();

-- Step 3: User browses meditation audio
SELECT * FROM audio_resource WHERE category = 'meditation' ORDER BY id DESC LIMIT 10 OFFSET 0;

-- Step 4: User plays audio id=7, listened for 300 seconds
INSERT INTO user_audio_playback (user_id, audio_id, listened_at, listened_seconds)
VALUES (1, 7, NOW(), 300);

-- Step 5: User starts a focus session
INSERT INTO user_activity_record (user_id, activity_type, start_time, status)
VALUES (1, 'focus', NOW(), 0);

-- Step 6: User finishes the focus session (25 minutes)
UPDATE user_activity_record
SET status = 1, end_time = NOW(), duration_min = 25
WHERE user_id = 1 AND activity_type = 'focus' AND status = 0
ORDER BY start_time DESC
LIMIT 1;

-- Step 7: Admin checks today's activity stats
SELECT activity_type, COUNT(*) AS usage_count
FROM user_activity_record
WHERE DATE(start_time) = CURDATE()
GROUP BY activity_type;
```
