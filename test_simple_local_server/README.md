# H5本地服务器

基于Node.js + Express的本地H5项目服务器，支持通过IP地址访问前端页面。

## 功能特性

- ✅ 静态文件服务
- ✅ 支持IP地址访问
- ✅ 跨域请求支持(CORS)
- ✅ 自动获取本机IP地址
- ✅ API接口支持
- ✅ 优雅关闭
- ✅ 详细的启动日志

## 快速开始

### 方法一：使用启动脚本（推荐）

```bash
# 给启动脚本执行权限
chmod +x start.sh

# 运行启动脚本
./start.sh
```

### 方法二：手动启动

```bash
# 1. 安装依赖
npm install

# 2. 启动服务器
npm start

# 或者使用开发模式（自动重启）
npm run dev
```

## 启动命令详解

### `npm start` vs `npm run dev`

| 命令 | 说明 | 适用场景 | 特点 |
|------|------|----------|------|
| `npm start` | **生产模式启动** | 正式运行、演示、部署 | • 使用 `node server.js` 直接运行<br>• 性能更好，资源占用更少<br>• 代码修改后需要手动重启<br>• 适合稳定运行环境 |
| `npm run dev` | **开发模式启动** | 开发调试、代码修改 | • 使用 `nodemon server.js` 运行<br>• 文件变化时自动重启服务器<br>• 开发效率更高<br>• 资源占用稍多（监听文件变化） |

### 具体区别

#### 1. **自动重启功能**
```bash
# npm start - 手动重启 Express 服务器！
npm start
# 修改server.js后需要按Ctrl+C停止，再次运行npm start

# npm run dev - 自动重启 Express 服务器！
npm run dev
# 修改server.js后会自动检测并重启服务器
```

#### 2. **底层命令**
```bash
npm start    # 等同于: node server.js
npm run dev  # 等同于: nodemon server.js
```

#### 3. **使用建议**
- **开发阶段**: 使用 `npm run dev`，频繁修改代码时更方便
- **生产环境**: 使用 `npm start`，更稳定高效
- **演示展示**: 使用 `npm start`，避免不必要的文件监听

### 示例对比

```bash
# 开发模式 - 推荐开发时使用
npm run dev
# 输出: [nodemon] starting `node server.js`
# 修改代码后: [nodemon] restarting due to changes...

# 生产模式 - 推荐正式运行时使用  
npm start
# 输出: 🚀 H5本地服务器已启动！
# 修改代码后: 需要手动重启
```

### 交互式启动演示

我们还提供了一个交互式演示脚本，帮助你更好地理解两种模式的区别：

```bash
# 运行交互式演示
./demo-commands.sh
```

该脚本会：
- 📋 显示两种模式的详细对比
- 🎯 让你选择启动模式
- 💡 提供相应的使用提示

## 访问方式

启动成功后，控制台会显示访问地址：

- **本地访问**: http://localhost:3000
- **局域网访问**: http://[你的IP地址]:3000

### 可用页面

- 首页: `/` 或 `/index.html`
- 关于页面: `/about` 或 `/about.html`  
- 联系页面: `/contact` 或 `/contact.html`
- API状态: `/api/status`

## 配置选项

### 修改端口

你可以通过以下方式修改服务器端口：

```bash
# 临时修改端口为8080
PORT=8080 npm start

# 或者在.env文件中设置
echo "PORT=8080" > .env
```

### 环境变量

- `PORT`: 服务器端口，默认3000

## 项目结构

```
test_simple_local_server/
├── public/              # 静态文件目录
│   ├── index.html      # 首页
│   ├── about.html      # 关于页面
│   └── contact.html    # 联系页面
├── server.js           # Express服务器
├── package.json        # 项目配置
├── start.sh           # 快速启动脚本
├── demo-commands.sh   # 交互式启动演示
└── README.md          # 说明文档
```

## 移动端访问

1. 确保电脑和手机连接在同一个WiFi网络
2. 在手机浏览器中输入控制台显示的IP地址
3. 例如：`http://192.168.1.100:3000`

## 停止服务器

在控制台中按 `Ctrl+C` 即可优雅关闭服务器。

## 常见问题

### 1. 无法通过IP访问

- 检查防火墙设置，确保端口3000没有被阻止
- 确保设备在同一局域网内
- 尝试关闭系统防火墙测试

### 2. 端口被占用

```bash
# 查看端口占用
lsof -i :3000

# 终止占用进程
kill -9 [进程ID]

# 或者使用其他端口
PORT=8080 npm start
```

### 3. 权限问题

```bash
# 给启动脚本执行权限
chmod +x start.sh
```

## 前后端文件详解

### 📋 文件作用分析

我们的项目包含两类文件：**服务器文件** 和 **前端文件**，它们各自承担不同的职责但紧密协作。

#### 📦 `package.json` - 项目配置文件 (100% 服务器相关)

| 配置项 | 作用 | 与前端关系 |
|--------|------|-----------|
| `"main": "server.js"` | 指定服务器入口文件 | ❌ 纯服务器配置 |
| `"scripts"` | 定义服务器启动命令 | ❌ 用于启动后端服务器 |
| `"express": "^4.18.2"` | Web服务器框架 | ❌ 后端框架 |
| `"cors": "^2.8.5"` | 跨域支持 | ⚡ 为前端提供跨域支持 |
| `"nodemon": "^3.0.1"` | 开发时自动重启 | ❌ 纯开发工具 |

**总结**: `package.json` 主要是服务器配置，但其中的 `cors` 是专门为了服务前端而添加的。

#### 🖥️ `server.js` - 服务器代码 (服务器代码，但服务于前端)

| 代码功能 | 与前端关系 | 说明 |
|----------|-----------|------|
| `express.static('public')` | ✅ **直接服务前端** | 提供HTML/CSS/JS文件 |
| 路由 (`/, /about, /contact`) | ✅ **直接服务前端** | 响应前端页面请求 |
| `cors()` | ✅ **支持前端** | 允许前端跨域请求 |
| `/api/status` 接口 | ✅ **为前端提供数据** | 前端可调用的API |
| 服务器监听 (port 3000) | ✅ **为前端提供入口** | 前端访问的地址 |

#### 📁 `public/` 目录 - 前端文件 (100% 前端)

| 文件 | 作用 | 与服务器关系 |
|------|------|-------------|
| `index.html` | 前端首页 | ✅ 通过服务器提供给浏览器 |
| `about.html` | 关于页面 | ✅ 通过服务器路由访问 |
| `contact.html` | 联系页面 | ✅ 通过服务器路由访问 |

### 🔗 前后端关系图

```
前端文件 (public/)          服务器文件 (server.js + package.json)
├── index.html     ←────┐
├── about.html     ←────┤  📡 Express服务器
└── contact.html   ←────┘  ├── 静态文件服务
                          ├── 路由处理  
                          ├── API接口
                          └── 跨域支持
```

### 🎯 核心理解

#### 1. **`package.json` 和 `server.js` 是服务器文件**
- 它们运行在 **Node.js 后端环境**
- 负责启动和配置 **Web服务器**
- 为前端文件提供网络访问能力

#### 2. **但它们的主要目的是服务前端**
- 📁 **静态文件服务**: 让浏览器能访问HTML文件
- 🛣️ **路由处理**: 处理前端页面的URL请求  
- 🔌 **API接口**: 为前端提供数据
- 🌐 **网络访问**: 让前端可以通过IP访问

#### 3. **完整工作流程**：
```
1. npm start → 启动服务器 (server.js)
2. 服务器读取配置 (package.json)
3. 服务器监听端口3000
4. 浏览器访问 http://localhost:3000
5. 服务器返回 public/index.html
6. 前端页面在浏览器中显示
```

### 📝 **为什么需要服务器？**

#### ❌ **直接打开HTML文件的限制**：
```
file:///Users/chomay/Desktop/h5+server/test_simple_local_server/public/index.html
```
- 只能本地访问
- 无法通过IP地址分享
- 无法在手机上访问
- 无法提供API数据

#### ✅ **通过服务器访问的优势**：
```
http://192.168.3.111:3000
```
- 可以通过IP地址访问
- 手机、平板等设备都能访问
- 可以提供API接口
- 支持跨域请求
- 更接近真实的Web环境

### 🎲 **实际示例对比**

#### 情况一：直接打开HTML文件
```bash
# 只能这样访问
open /Users/chomay/Desktop/h5+server/test_simple_local_server/public/index.html
# 地址栏显示：file:///Users/...
# 只能在本机浏览器查看
```

#### 情况二：通过服务器访问
```bash
# 启动服务器
npm start

# 多种访问方式
http://localhost:3000          # 本机访问
http://192.168.3.111:3000     # 局域网访问
http://192.168.3.111:3000/about   # 其他页面
http://192.168.3.111:3000/api/status   # API接口
```

### 🎯 **总结回答**

- **`package.json`**: 主要是服务器配置，但为了服务前端而存在
- **`server.js`**: 是服务器代码，但其目的是让前端页面能通过网络访问
- **`public/` 文件**: 纯前端文件，通过服务器提供给用户

**简单说**: 
- 前端文件 = 网页内容 📄
- 服务器文件 = 网页的"快递员" 🚚
- 没有服务器，前端文件就无法通过网络传递给其他设备！

## 开发说明

本项目使用以下技术栈：

- **Node.js**: JavaScript运行时
- **Express**: Web框架
- **CORS**: 跨域支持
- **Path**: 路径处理
- **OS**: 系统信息获取

## 许可证

MIT License 