# zw-019 酒店管理系统

## 简介
Python + Vue 全栈项目。FastAPI 后端 + Vue3 前端，支持房型管理、房间管理、客户管理、预订管理、入住退房、消费与支付记录。

## 技术栈
- 后端：Python 3.9 + FastAPI + SQLAlchemy + PyMySQL + python-jose + bcrypt
- 前端：Vue 3 + Vite + Element Plus + Pinia + Vue Router

## 快速运行

### 1. 数据库
创建 MySQL 数据库并导入初始数据：
```bash
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS zw019 DEFAULT CHARSET utf8mb4;"
mysql -u root -p zw019 < sql/init.sql
```

### 2. 后端
```bash
cd backend
cp .env.example .env
# 编辑 .env 中的 DATABASE_URL
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python run.py
```
后端运行在 http://localhost:8000

### 3. 前端
```bash
cd frontend
npm install
npm run dev
```
前端运行在 http://localhost:5173

### 便携模式（无 pip 安装）
```bash
cd backend
python run.py
```

## 默认账号
- admin / 123456（管理员）
- receptionist1 / 123456（前台）
- manager1 / 123456（经理）
