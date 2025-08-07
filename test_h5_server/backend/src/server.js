const express = require('express');
const cors = require('cors');
const path = require('path');
const os = require('os');

// 获取本机IP地址
function getLocalIP() {
  const interfaces = os.networkInterfaces();
  for (const name of Object.keys(interfaces)) {
    for (const iface of interfaces[name]) {
      if (iface.family === 'IPv4' && !iface.internal) {
        return iface.address;
      }
    }
  }
  return 'localhost';
}

// 动态生成CORS允许的源地址
function generateCorsOrigins() {
  const localIP = getLocalIP();
  const frontendPorts = [8080, 8081, 8082]; // 支持的前端端口
  
  const origins = [];
  
  // 添加localhost和127.0.0.1的各个端口
  frontendPorts.forEach(port => {
    origins.push(`http://localhost:${port}`);
    origins.push(`http://127.0.0.1:${port}`);
  });
  
  // 添加动态获取的IP地址的各个端口
  if (localIP !== 'localhost') {
    frontendPorts.forEach(port => {
      origins.push(`http://${localIP}:${port}`);
    });
  }
  
  return origins;
}

const app = express();
const PORT = process.env.PORT || 3001;

// 中间件配置 - 使用动态CORS配置
const corsOrigins = generateCorsOrigins();
console.log('🔗 CORS允许的源地址:', corsOrigins);

app.use(cors({
  origin: corsOrigins,
  methods: ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
  allowedHeaders: ['Content-Type', 'Authorization'],
  credentials: true
}));

app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// 请求日志中间件
app.use((req, res, next) => {
  const timestamp = new Date().toLocaleString('zh-CN');
  console.log(`${timestamp} - ${req.method} ${req.url}`);
  next();
});

// API路由
app.get('/api/health', (req, res) => {
  res.json({
    success: true,
    message: 'Backend API服务正常',
    timestamp: new Date().toISOString(),
    uptime: process.uptime(),
    version: '1.0.0',
    port: PORT
  });
});

// 服务器信息接口 - 动态返回IP地址等信息
app.get('/api/server-info', (req, res) => {
  const localIP = getLocalIP();
  res.json({
    success: true,
    data: {
      localIP: localIP,
      port: PORT,
      frontendPort: 8082,
      localUrls: {
        frontend: `http://localhost:8082`,
        backend: `http://localhost:${PORT}/api`
      },
      networkUrls: {
        frontend: `http://${localIP}:8082`,
        backend: `http://${localIP}:${PORT}/api`
      },
      corsOrigins: corsOrigins
    },
    timestamp: new Date().toISOString()
  });
});

// 用户API示例
app.get('/api/users', (req, res) => {
  res.json({
    success: true,
    data: [
      { id: 1, name: '张三', email: 'zhangsan@example.com' },
      { id: 2, name: '李四', email: 'lisi@example.com' }
    ],
    total: 2
  });
});

app.post('/api/users', (req, res) => {
  const { name, email } = req.body;
  
  if (!name || !email) {
    return res.status(400).json({
      success: false,
      message: '姓名和邮箱都是必填的'
    });
  }
  
  const newUser = {
    id: Date.now(),
    name,
    email,
    createdAt: new Date().toISOString()
  };
  
  res.status(201).json({
    success: true,
    message: '用户创建成功',
    data: newUser
  });
});

// 静态资源API（如果需要）
app.get('/api/assets/*', (req, res) => {
  const filePath = req.params[0];
  res.sendFile(path.join(__dirname, '../../shared/assets', filePath));
});

// 404处理
app.use('/api/*', (req, res) => {
  res.status(404).json({
    success: false,
    message: 'API接口不存在',
    path: req.url
  });
});

// 全局错误处理
app.use((err, req, res, next) => {
  console.error('服务器错误:', err);
  res.status(500).json({
    success: false,
    message: '服务器内部错误',
    error: process.env.NODE_ENV === 'development' ? err.message : undefined
  });
});

app.listen(PORT, '0.0.0.0', () => {
  const localIP = getLocalIP();
  console.log(`🚀 后端服务器已启动！`);
  console.log(`📱 本地API: http://localhost:${PORT}/api`);
  console.log(`🌐 网络API: http://${localIP}:${PORT}/api`);
  console.log(`📋 可用接口:`);
  console.log(`   GET  /api/health - 健康检查`);
  console.log(`   GET  /api/server-info - 服务器信息（包含动态IP）`);
  console.log(`   GET  /api/users - 获取用户列表`);
  console.log(`   POST /api/users - 创建新用户`);
  console.log(`\n💻 前端开发服务器建议运行在:`);
  console.log(`   本地: http://localhost:8082`);
  console.log(`   网络: http://${localIP}:8082`);
  console.log(`🔗 CORS已动态配置允许前端访问`);
  console.log(`📱 移动设备访问: 确保设备连接同一WiFi，访问 http://${localIP}:8082`);
}); 