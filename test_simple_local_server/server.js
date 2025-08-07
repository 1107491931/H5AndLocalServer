const express = require('express');
const path = require('path');
const cors = require('cors');
const os = require('os');

const app = express();
const PORT = process.env.PORT || 3000;

// 启用CORS以支持跨域请求
app.use(cors());

// 解析JSON请求体
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// 设置静态文件目录
app.use(express.static(path.join(__dirname, 'public')));

// 首页路由
app.get('/', (req, res) => {
    res.sendFile(path.join(__dirname, 'public', 'index.html'));
});

// 关于页面路由
app.get('/about', (req, res) => {
    res.sendFile(path.join(__dirname, 'public', 'about.html'));
});

// 联系页面路由
app.get('/contact', (req, res) => {
    res.sendFile(path.join(__dirname, 'public', 'contact.html'));
});

// API接口示例
app.get('/api/status', (req, res) => {
    res.json({
        status: 'success',
        message: '服务器运行正常',
        timestamp: new Date().toISOString(),
        server: getServerInfo()
    });
});

// 获取服务器信息
function getServerInfo() {
    const interfaces = os.networkInterfaces();
    const addresses = [];
    
    for (const name of Object.keys(interfaces)) {
        for (const interface of interfaces[name]) {
            if (interface.family === 'IPv4' && !interface.internal) {
                addresses.push(interface.address);
            }
        }
    }
    
    return {
        hostname: os.hostname(),
        platform: os.platform(),
        arch: os.arch(),
        ip_addresses: addresses,
        uptime: os.uptime()
    };
}

// 获取本机IP地址
function getLocalIPAddress() {
    const interfaces = os.networkInterfaces();
    for (const name of Object.keys(interfaces)) {
        for (const interface of interfaces[name]) {
            // 跳过内部地址和IPv6地址
            if (interface.family === 'IPv4' && !interface.internal) {
                return interface.address;
            }
        }
    }
    return 'localhost';
}

// 启动服务器
app.listen(PORT, '0.0.0.0', () => {
    const localIP = getLocalIPAddress();
    console.log('='.repeat(60));
    console.log('🚀 H5本地服务器已启动！');
    console.log('='.repeat(60));
    console.log(`📅 启动时间: ${new Date().toLocaleString()}`);
    console.log(`🖥️  端口号: ${PORT}`);
    console.log(`🌐 本地访问: http://localhost:${PORT}`);
    console.log(`📱 局域网访问: http://${localIP}:${PORT}`);
    console.log('='.repeat(60));
    console.log('📁 静态文件目录: ./public');
    console.log('📋 可用页面:');
    console.log(`   - 首页: http://${localIP}:${PORT}/`);
    console.log(`   - 关于: http://${localIP}:${PORT}/about`);
    console.log(`   - 联系: http://${localIP}:${PORT}/contact`);
    console.log(`   - API: http://${localIP}:${PORT}/api/status`);
    console.log('='.repeat(60));
    console.log('💡 提示: 确保设备在同一局域网内即可通过IP访问');
    console.log('🛑 按 Ctrl+C 停止服务器');
    console.log('='.repeat(60));
});

// 优雅关闭
process.on('SIGINT', () => {
    console.log('\n🛑 正在关闭服务器...');
    process.exit(0);
});

process.on('SIGTERM', () => {
    console.log('\n🛑 服务器被终止');
    process.exit(0);
}); 