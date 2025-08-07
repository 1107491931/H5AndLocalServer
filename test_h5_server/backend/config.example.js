// 后端配置文件示例
module.exports = {
  // 服务器配置
  server: {
    port: process.env.PORT || 3000,
    host: '0.0.0.0',
    env: process.env.NODE_ENV || 'development'
  },
  
  // CORS配置
  cors: {
    origin: [
      'http://localhost:8080',
      'http://127.0.0.1:8080',
      'http://192.168.1.100:8080' // 根据实际IP调整
    ],
    methods: ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
    allowedHeaders: ['Content-Type', 'Authorization'],
    credentials: true
  },
  
  // API配置
  api: {
    prefix: '/api',
    version: 'v1',
    timeout: 30000 // 30秒超时
  },
  
  // 日志配置
  logging: {
    level: process.env.LOG_LEVEL || 'debug',
    format: 'combined' // combined, short, tiny
  }
}; 