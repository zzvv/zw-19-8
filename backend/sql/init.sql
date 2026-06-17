CREATE DATABASE IF NOT EXISTS zw019 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE zw019;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    real_name VARCHAR(50),
    phone VARCHAR(20),
    role VARCHAR(20) DEFAULT 'receptionist',
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS room_types (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    base_price DECIMAL(10,2) NOT NULL,
    area INT,
    bed_type VARCHAR(20),
    capacity INT DEFAULT 2,
    amenities VARCHAR(255),
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS rooms (
    id INT AUTO_INCREMENT PRIMARY KEY,
    room_no VARCHAR(20) NOT NULL UNIQUE,
    room_type_id INT,
    floor VARCHAR(10),
    status VARCHAR(20) DEFAULT 'available',
    remark VARCHAR(255),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (room_type_id) REFERENCES room_types(id)
);

CREATE TABLE IF NOT EXISTS guests (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    phone VARCHAR(20),
    id_card VARCHAR(18),
    member_level VARCHAR(20) DEFAULT 'normal',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS reservations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    reservation_no VARCHAR(32) NOT NULL UNIQUE,
    guest_id INT,
    room_id INT,
    check_in_date DATE NOT NULL,
    check_out_date DATE NOT NULL,
    nights INT DEFAULT 1,
    total_amount DECIMAL(10,2) DEFAULT 0,
    status VARCHAR(20) DEFAULT 'pending',
    source VARCHAR(20) DEFAULT 'walkin',
    remark VARCHAR(255),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (guest_id) REFERENCES guests(id),
    FOREIGN KEY (room_id) REFERENCES rooms(id)
);

CREATE TABLE IF NOT EXISTS check_ins (
    id INT AUTO_INCREMENT PRIMARY KEY,
    reservation_id INT,
    guest_id INT,
    room_id INT,
    check_in_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    check_out_time DATETIME,
    deposit DECIMAL(10,2) DEFAULT 0,
    status VARCHAR(20) DEFAULT 'active',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (reservation_id) REFERENCES reservations(id),
    FOREIGN KEY (guest_id) REFERENCES guests(id),
    FOREIGN KEY (room_id) REFERENCES rooms(id)
);

CREATE TABLE IF NOT EXISTS charges (
    id INT AUTO_INCREMENT PRIMARY KEY,
    check_in_id INT,
    item_name VARCHAR(50) NOT NULL,
    quantity INT DEFAULT 1,
    unit_price DECIMAL(10,2) DEFAULT 0,
    amount DECIMAL(10,2) DEFAULT 0,
    charge_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    remark VARCHAR(255),
    FOREIGN KEY (check_in_id) REFERENCES check_ins(id)
);

CREATE TABLE IF NOT EXISTS payments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    check_in_id INT,
    amount DECIMAL(10,2) NOT NULL,
    payment_method VARCHAR(20) DEFAULT 'cash',
    pay_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    remark VARCHAR(255),
    FOREIGN KEY (check_in_id) REFERENCES check_ins(id)
);

-- Seed data
INSERT INTO users (username, password_hash, real_name, phone, role) VALUES
('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewKyNiAYMyzJ/I1K', '管理员', '13800138000', 'admin'),
('receptionist1', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewKyNiAYMyzJ/I1K', '前台小张', '13800138001', 'receptionist'),
('manager1', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewKyNiAYMyzJ/I1K', '经理李总', '13800138002', 'manager');

INSERT INTO room_types (name, base_price, area, bed_type, capacity, amenities, description) VALUES
('标准大床房', 299.00, 25, '1.8m大床', 2, 'WiFi/空调/电视/独立卫浴', '舒适标准大床房'),
('标准双床房', 329.00, 28, '1.2m双床', 2, 'WiFi/空调/电视/独立卫浴', '商务标准双床房'),
('豪华套房', 599.00, 45, '2.0m大床', 2, 'WiFi/空调/电视/浴缸/迷你吧', '宽敞豪华套房'),
('家庭房', 499.00, 40, '1.8m+1.2m', 3, 'WiFi/空调/电视/独立卫浴', '温馨家庭房');

INSERT INTO rooms (room_no, room_type_id, floor, status, remark) VALUES
('101', 1, '1F', 'available', NULL),
('102', 1, '1F', 'occupied', NULL),
('103', 2, '1F', 'available', NULL),
('201', 2, '2F', 'available', NULL),
('202', 1, '2F', 'cleaning', NULL),
('203', 3, '2F', 'available', NULL),
('301', 3, '3F', 'occupied', NULL),
('302', 4, '3F', 'available', NULL),
('303', 2, '3F', 'maintenance', '空调维修'),
('401', 1, '4F', 'available', NULL);

INSERT INTO guests (name, phone, id_card, member_level) VALUES
('张三', '13912345678', '310101199001011234', 'gold'),
('李四', '13887654321', '310101198505056789', 'silver'),
('王五', '13711112222', '310101200003031111', 'normal'),
('赵六', '13622223333', '310101199512122222', 'platinum');

INSERT INTO reservations (reservation_no, guest_id, room_id, check_in_date, check_out_date, nights, total_amount, status, source, remark) VALUES
('R202606090001', 1, 2, '2026-06-08', '2026-06-10', 2, 598.00, 'checked_in', 'phone', '电话预订'),
('R202606090002', 2, 7, '2026-06-09', '2026-06-11', 2, 1198.00, 'confirmed', 'ota', '携程'),
('R202606090003', 3, 1, '2026-06-10', '2026-06-12', 2, 598.00, 'pending', 'walkin', NULL),
('R202606090004', 4, 8, '2026-06-09', '2026-06-10', 1, 499.00, 'pending', 'phone', NULL);

INSERT INTO check_ins (reservation_id, guest_id, room_id, check_in_time, deposit, status) VALUES
(1, 1, 2, '2026-06-08 14:30:00', 500.00, 'active'),
(NULL, 2, 7, '2026-06-07 15:00:00', 1000.00, 'completed');

INSERT INTO charges (check_in_id, item_name, quantity, unit_price, amount, remark) VALUES
(1, '迷你吧饮料', 2, 15.00, 30.00, NULL),
(1, '洗衣服务', 1, 50.00, 50.00, NULL),
(2, '餐饮消费', 1, 128.00, 128.00, '早餐');

INSERT INTO payments (check_in_id, amount, payment_method, pay_time, remark) VALUES
(1, 598.00, 'wechat', '2026-06-08 14:35:00', '房费'),
(1, 500.00, 'cash', '2026-06-08 14:35:00', '押金'),
(2, 1198.00, 'alipay', '2026-06-07 15:05:00', '房费');

CREATE TABLE IF NOT EXISTS cleaning_tasks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    task_no VARCHAR(32) NOT NULL UNIQUE,
    room_id INT NOT NULL,
    check_in_id INT,
    housekeeper_id INT,
    dirt_level VARCHAR(20) DEFAULT 'medium',
    status VARCHAR(20) DEFAULT 'pending',
    priority INT DEFAULT 5,
    estimated_minutes INT DEFAULT 60,
    assigned_at DATETIME,
    started_at DATETIME,
    completed_at DATETIME,
    deadline DATETIME,
    accepted_at DATETIME,
    accept_result VARCHAR(20),
    reject_reason VARCHAR(255),
    remark VARCHAR(255),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (room_id) REFERENCES rooms(id),
    FOREIGN KEY (check_in_id) REFERENCES check_ins(id),
    FOREIGN KEY (housekeeper_id) REFERENCES users(id)
);

INSERT INTO users (username, password_hash, real_name, phone, role) VALUES
('cleaner1', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewKyNiAYMyzJ/I1K', '保洁王阿姨', '13800138003', 'housekeeper'),
('cleaner2', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewKyNiAYMyzJ/I1K', '保洁李阿姨', '13800138004', 'housekeeper'),
('cleaner3', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewKyNiAYMyzJ/I1K', '保洁张阿姨', '13800138005', 'housekeeper');

INSERT INTO cleaning_tasks (task_no, room_id, check_in_id, housekeeper_id, dirt_level, status, priority, estimated_minutes, assigned_at, started_at, deadline, remark) VALUES
('CT202606170001', 2, NULL, 4, 'medium', 'in_progress', 5, 60, '2026-06-17 10:00:00', '2026-06-17 10:15:00', '2026-06-17 14:00:00', '102房间退房清洁'),
('CT202606170002', 5, 2, 5, 'light', 'assigned', 3, 45, '2026-06-17 09:30:00', NULL, '2026-06-17 12:00:00', '202房间快速清洁'),
('CT202606170003', 7, NULL, NULL, 'heavy', 'pending', 8, 90, NULL, NULL, NULL, '301房间重度脏污，客人抽烟严重');
