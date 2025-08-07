# 🚀 H5项目 - 前后端分离版

一个基于 Node.js + Express 和 HTML5 的前后端分离项目，支持本地和IP地址访问，演示完整的前后端交互功能。

## 📋 项目概述

本项目采用前后端分离架构，包含：
- **前端**：HTML5 + CSS3 + JavaScript 静态页面
- **后端**：Node.js + Express RESTful API 服务器
- **部署**：支持本地和局域网IP地址访问
- **开发工具**：一键启动/停止脚本

## 📁 项目结构

```
test-h5/
├── README.md                    # 项目说明文档（本文件）
├── start-dev.sh               # 一键启动脚本
├── stop-dev.sh                # 一键停止脚本
├── backend/                   # 后端服务目录
│   ├── package.json          # 后端依赖配置
│   ├── package-lock.json     # 依赖版本锁定
│   ├── config.example.js     # 配置文件示例
│   ├── src/                  # 后端源码
│   │   └── server.js         # Express服务器主文件
│   ├── middleware/           # 中间件目录
│   ├── routes/              # 路由目录
│   └── node_modules/        # 依赖包目录
└── frontend/                 # 前端项目目录
    ├── package.json         # 前端依赖配置
    ├── src/                 # 前端源码（预留）
    └── public/              # 静态文件目录
        ├── index.html       # 主页面
        └── test/            # 测试页面
            ├── index.html   # 测试主页
            ├── about.html   # 关于页面
            └── contact.html # 联系页面
```

## 🔧 核心文件详解

### 📄 **backend/src/server.js**
- **作用**：Express 服务器主文件
- **功能**：
  - RESTful API 接口服务
  - CORS 跨域配置
  - 健康检查接口 (`/api/health`)
  - 用户管理接口 (`/api/users`)
  - 请求日志记录
  - 错误处理中间件

### 📄 **frontend/public/index.html**
- **作用**：前端主页面
- **功能**：
  - 响应式界面设计
  - 动态API地址配置
  - 后端连接状态检测
  - API接口测试功能
  - 支持localhost和IP地址访问

### 📄 **backend/package.json**
- **作用**：后端项目配置文件
- **依赖**：
  - `express`: Web框架
  - `cors`: 跨域资源共享
  - `nodemon`: 开发时自动重启（开发依赖）

### 📄 **frontend/package.json**
- **作用**：前端项目配置文件
- **依赖**：
  - `live-server`: 实时重载服务器（开发依赖）

### 📄 **start-dev.sh**
- **作用**：一键启动开发环境脚本
- **功能**：
  - 检查 Node.js 和 Python 环境
  - 端口冲突检测和清理
  - 并发启动前后端服务
  - 服务状态验证
  - 优雅停止处理

### 📄 **stop-dev.sh**
- **作用**：一键停止所有服务脚本
- **功能**：
  - 检测并停止后端服务（端口3001）
  - 检测并停止前端服务（端口8082）
  - 清理相关进程
  - 端口释放验证

## 🚀 快速开始

### **环境要求**
- Node.js >= 14.0.0
- Python 3.x（用于前端静态服务器）
- macOS/Linux 系统（脚本基于bash）

### **一键启动**
```bash
# 给脚本执行权限（首次运行）
chmod +x start-dev.sh stop-dev.sh

# 启动开发环境
./start-dev.sh
```

### **手动启动（可选）**

#### 启动后端服务：
```bash
cd backend
npm install          # 安装依赖（首次运行）
npm run dev          # 开发模式启动
# 或
npm start            # 生产模式启动
```

#### 启动前端服务：
```bash
cd frontend
python3 -m http.server 8082 --directory public
# 或使用 live-server（需要安装）
npm install          # 安装 live-server
npm run dev          # 启动带热重载的服务器
```

## 🌐 访问方式

### **本地访问**
- 前端页面：`http://localhost:8082`
- 后端API：`http://localhost:3001/api`

### **局域网访问（动态IP）**
项目会自动检测本机IP地址，无需手动配置：
- 前端页面：`http://[动态IP]:8082`
- 后端API：`http://[动态IP]:3001/api`

**IP地址获取方式**：
- 启动时自动检测本机真实IP地址
- 支持多种获取方式（ifconfig、ip命令、hostname等）
- CORS配置自动包含检测到的IP地址
- 前端页面动态显示当前访问地址

> **注意**：IP地址会根据您的网络环境自动获取，无需手动配置

### **查看当前IP地址**
启动服务后，可通过以下方式查看：
1. 查看启动日志中显示的IP地址
2. 访问API接口：`GET /api/server-info`
3. 在浏览器控制台查看服务器信息

## 🛑 停止服务

### **一键停止**
```bash
./stop-dev.sh
```

### **手动停止**
```bash
# 方式1：在启动终端按 Ctrl+C

# 方式2：查找并杀死进程
lsof -ti:3001 | xargs kill -9  # 停止后端
lsof -ti:8082 | xargs kill -9  # 停止前端
```

## 📡 API 接口文档

### **基础信息**
- 基础URL：`http://localhost:3001/api` 或 `http://IP地址:3001/api`
- 请求格式：JSON
- 响应格式：JSON

### **接口列表**

#### 1. 健康检查
```
GET /api/health
```
**响应示例**：
```json
{
  "success": true,
  "message": "Backend API服务正常",
  "timestamp": "2025-08-06T15:30:00.000Z",
  "uptime": 120.5,
  "version": "1.0.0",
  "port": "3001"
}
```

#### 2. 服务器信息（动态IP）
```
GET /api/server-info
```
**响应示例**：
```json
{
  "success": true,
  "data": {
    "localIP": "192.168.1.100",
    "port": 3001,
    "frontendPort": 8082,
    "localUrls": {
      "frontend": "http://localhost:8082",
      "backend": "http://localhost:3001/api"
    },
    "networkUrls": {
      "frontend": "http://192.168.1.100:8082",
      "backend": "http://192.168.1.100:3001/api"
    },
    "corsOrigins": [
      "http://localhost:8080",
      "http://127.0.0.1:8080",
      "http://192.168.1.100:8080",
      "..."
    ]
  },
  "timestamp": "2025-08-06T15:30:00.000Z"
}
```

#### 3. 获取用户列表
```
GET /api/users
```
**响应示例**：
```json
{
  "success": true,
  "data": [
    {"id": 1, "name": "张三", "email": "zhangsan@example.com"},
    {"id": 2, "name": "李四", "email": "lisi@example.com"}
  ],
  "total": 2
}
```

#### 4. 创建用户
```
POST /api/users
Content-Type: application/json

{
  "name": "王五",
  "email": "wangwu@example.com"
}
```
**响应示例**：
```json
{
  "success": true,
  "message": "用户创建成功",
  "data": {
    "id": 1625097600000,
    "name": "王五",
    "email": "wangwu@example.com",
    "createdAt": "2025-08-06T15:30:00.000Z"
  }
}
```

## 🔧 开发配置

### **端口配置**
- 后端API服务：`3001`
- 前端静态服务：`8082`

### **CORS配置**
后端已配置允许以下域名访问：
- `http://localhost:8082`
- `http://127.0.0.1:8082`
- `http://192.168.3.111:8082`

### **环境变量**
```bash
# 后端端口（可选，默认3001）
export PORT=3001

# Node环境（开发/生产）
export NODE_ENV=development
```

## 📱 移动设备访问

1. 确保移动设备与电脑连接到同一WiFi网络
2. 在移动设备浏览器中访问：`http://192.168.3.111:8082`
3. 可测试所有API功能

## 🛠️ 故障排除

### **常见问题**

#### 1. 端口被占用
```bash
# 查看端口占用
lsof -i :3001
lsof -i :8082

# 强制释放端口
./stop-dev.sh
```

#### 2. 后端连接失败
- 检查后端服务是否启动：`curl http://localhost:3001/api/health`
- 检查CORS配置是否包含当前访问域名
- 查看后端控制台错误日志

#### 3. 前端无法访问
- 确认Python HTTP服务器是否启动
- 检查防火墙设置
- 验证IP地址是否正确

#### 4. 脚本权限问题
```bash
chmod +x start-dev.sh stop-dev.sh
```

### **调试模式**
- 后端日志：启动时会显示详细的请求日志
- 前端调试：打开浏览器开发者工具查看控制台

## 🔄 技术栈

### **前端技术**
- HTML5：语义化标签
- CSS3：响应式设计、Grid布局、渐变背景
- JavaScript ES6+：Fetch API、异步处理、DOM操作

### **后端技术**
- Node.js：JavaScript运行时
- Express：Web应用框架
- CORS：跨域资源共享中间件

### **开发工具**
- nodemon：开发时自动重启
- live-server：前端热重载
- Python HTTP Server：轻量级静态服务器

## 📈 扩展功能

### **已实现功能**
- ✅ 前后端分离架构
- ✅ RESTful API设计
- ✅ CORS跨域配置
- ✅ 响应式界面设计
- ✅ 动态IP地址获取和配置
- ✅ 自适应CORS源地址配置
- ✅ 一键启动/停止脚本
- ✅ 健康检查和状态监控
- ✅ 服务器信息API接口
- ✅ 请求日志记录
- ✅ 错误处理机制
- ✅ 移动设备网络访问支持

### **可扩展功能**
- 🔲 数据库集成（MySQL/MongoDB）
- 🔲 用户认证和授权
- 🔲 文件上传功能
- 🔲 WebSocket实时通信
- 🔲 Docker容器化部署
- 🔲 单元测试和集成测试
- 🔲 API文档自动生成
- 🔲 前端框架集成（Vue/React）

## 📞 技术支持

如果您在使用过程中遇到问题，可以：
1. 查看控制台错误日志
2. 检查网络连接状态
3. 验证服务器配置
4. 参考故障排除章节

---

**项目版本**：v1.0.0  
**最后更新**：2025年8月  
**兼容性**：Node.js 14+, Python 3+, 现代浏览器 