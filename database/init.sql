CREATE DATABASE IF NOT EXISTS telecom CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE telecom;

CREATE TABLE IF NOT EXISTS user (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(100) NOT NULL,
    register_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS sum (
    user_id INT PRIMARY KEY,
    login_count INT NOT NULL DEFAULT 0,
    online_duration INT NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS detail (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    first_login_time DATETIME,
    online_duration INT NOT NULL DEFAULT 0,
    INDEX idx_user_id (user_id)
);

CREATE TABLE IF NOT EXISTS cleanMap (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    login_time DATETIME NOT NULL,
    ip VARCHAR(50),
    area INT,
    request_type INT,
    channel INT,
    INDEX idx_user_id (user_id)
);

CREATE TABLE IF NOT EXISTS t_dim_area (
    code INT PRIMARY KEY,
    name VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS t_dim_channel (
    code INT PRIMARY KEY,
    name VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS t_dim_requesttype (
    code INT PRIMARY KEY,
    name VARCHAR(50) NOT NULL
);

INSERT IGNORE INTO t_dim_area (code, name) VALUES 
(0, '浙江省丽水市'),
(1, '福建省南平市'),
(2, '福建省福州市');

INSERT IGNORE INTO t_dim_channel (code, name) VALUES 
(0, '手机'),
(1, 'PC'),
(2, '平板电脑');

INSERT IGNORE INTO t_dim_requesttype (code, name) VALUES 
(0, 'GET方式'),
(1, 'POST方式');

DROP VIEW IF EXISTS v_area_channel;
CREATE VIEW v_area_channel AS
SELECT a.name AS area_name, c.name AS channel_name, COUNT(*) AS user_count
FROM cleanMap cm
JOIN t_dim_area a ON cm.area = a.code
JOIN t_dim_channel c ON cm.channel = c.code
GROUP BY a.name, c.name;

DROP VIEW IF EXISTS v_area_requesttype;
CREATE VIEW v_area_requesttype AS
SELECT a.name AS area_name, rt.name AS requesttype_name, COUNT(*) AS user_count
FROM cleanMap cm
JOIN t_dim_area a ON cm.area = a.code
JOIN t_dim_requesttype rt ON cm.request_type = rt.code
GROUP BY a.name, rt.name;

DROP VIEW IF EXISTS v_channelno;
CREATE VIEW v_channelno AS
SELECT c.name AS channel_name, COUNT(*) AS user_count
FROM cleanMap cm
JOIN t_dim_channel c ON cm.channel = c.code
GROUP BY c.name;

DROP VIEW IF EXISTS v_user_login;
CREATE VIEW v_user_login AS
SELECT s.user_id, s.login_count, d.first_login_time, s.online_duration
FROM sum s
JOIN detail d ON s.user_id = d.user_id;

DROP VIEW IF EXISTS v_user_detail;
CREATE VIEW v_user_detail AS
SELECT d.user_id, d.first_login_time, d.online_duration, cm.login_time, cm.ip, a.name AS area_name, rt.name AS requesttype_name, c.name AS channel_name
FROM detail d
JOIN cleanMap cm ON d.user_id = cm.user_id
JOIN t_dim_area a ON cm.area = a.code
JOIN t_dim_channel c ON cm.channel = c.code
JOIN t_dim_requesttype rt ON cm.request_type = rt.code;