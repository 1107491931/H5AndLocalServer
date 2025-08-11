# APNs推送工具 - 极简版

## 简介
这是一个专门支持.p12证书的苹果推送通知(APNs)工具，已精简至核心功能。**仅支持从JSON文件读取推送内容**，确保推送格式的专业性和一致性。

## 文件结构
```
python_apns_push_tool/
├── apns_push_p12.py      # 推送工具（唯一工具）
├── apns_web_ui.html      # Web可视化界面
├── requirements.txt      # 依赖包
├── sample_payload.json   # 示例推送内容
├── cert/                 # 证书目录(示例)
└── README.md             # 本文档
```

## 快速开始

### 方法1：使用Web界面（推荐新手）

1. **打开Web界面**
```bash
# 用浏览器打开
open apns_web_ui.html
# 或者双击 apns_web_ui.html 文件
```

2. **填写推送信息**
- 选择.p12证书文件
- 输入证书密码
- 输入设备Token
- 编辑JSON推送内容（有模板可选）
- 选择优先级和环境
- 生成推送命令

3. **执行推送**
- 复制生成的命令
- 在终端中执行

### 方法2：使用命令行（推荐熟练用户）

### 1. 安装依赖
```bash
# 进入命令行工具目录
cd python_apns_push_tool/local_push

# 安装依赖
pip3 install -r requirements.txt
```

### 2. 发送推送
```bash
# 在local_push目录下运行
python3 apns_push_p12.py --cert ../cert/your_cert.p12 --password your_password --token your_device_token --payload sample_payload.json

# 使用绝对路径
python3 apns_push_p12.py --cert /path/to/your_cert.p12 --password your_password --token your_device_token --payload sample_payload.json

# 生产环境推送
python3 apns_push_p12.py --cert ../cert/your_cert.p12 --password your_password --token your_device_token --payload sample_payload.json --production
```

## 重要参数

| 参数 | 说明 | 必填 | 类型 |
|------|------|------|------|
| `--cert` | .p12证书文件路径 | ✅ | string |
| `--password` | 证书密码 | ❌ | string |
| `--token` | 设备Token | ✅ | string |
| `--payload` | JSON文件路径 | ✅ | string |
| `--production` | 生产环境模式 | ❌ | flag |
| `--priority` | 推送优先级：1(低)/5(中)/10(高，默认) | ❌ | int |
| `--collapse-id` | 折叠ID（消息合并） | ❌ | string |
| `--push-type` | 推送类型 | ❌ | string |

## 高级功能

### 完整参数示例
```bash
python3 apns_push_p12.py \
  --cert cert/your_cert.p12 \
  --password "your_password" \
  --token "your_device_token" \
  --payload sample_payload.json \
  --priority 10 \
  --production \
  --push-type alert \
  --collapse-id "news-sports"
```

### collapse-id 说明
- **用途**: 消息合并，相同ID的推送只显示最新的
- **类型**: 字符串，最大64字节
- **示例**: `"chat-room-123"`, `"news-category"`, `"system-update"`

### priority 说明
推送优先级控制消息的紧急程度和处理方式：

| 优先级 | 名称 | 用途 | 适用场景 | 特点 |
|--------|------|------|----------|------|
| 10 | 高优先级(默认) | 立即推送 | 紧急通知、聊天消息、实时警报 | 立即唤醒设备，立即显示，消耗更多电量 |
| 5 | 中等优先级 | 正常推送 | 新闻推送、社交媒体通知、一般应用更新 | 在合适时机推送，平衡体验和电池寿命 |
| 1 | 低优先级 | 后台推送 | 静默推送、后台数据同步、非紧急内容更新 | 设备空闲时推送，最省电，可能延迟较长 |

### 推送负载格式
创建自己的JSON文件，格式如下：
```json
{
  "aps": {
    "alert": {
      "title": "推送标题",
      "body": "推送内容",
      "subtitle": "副标题"
    },
    "badge": 1,
    "sound": "default",
    "mutable-content": 1
  },
  "custom_data": {
    "user_id": "12345",
    "action": "open_chat"
  }
}
```

## 常见问题

### 获取设备Token (iOS)
```swift
// 在AppDelegate中实现
func application(_ application: UIApplication, didRegisterForRemoteNotificationsWithDeviceToken deviceToken: Data) {
    let token = deviceToken.map { String(format: "%02.2hhx", $0) }.joined()
    print("Device Token: \(token)")
}
```

### 安装依赖问题
如果遇到权限错误，可以使用虚拟环境：
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
pip install -r requirements.txt
```

### 创建推送JSON文件
可以参考 `sample_payload.json` 创建自己的推送内容：
```bash
cp sample_payload.json my_push.json
# 编辑 my_push.json，修改推送内容
python3 apns_push_p12.py --cert cert.p12 --token TOKEN --payload my_push.json
```

### 证书路径说明
`--cert` 参数支持多种路径格式：

| 路径类型 | 示例 | 说明 |
|----------|------|------|
| 相对路径 | `cert/my_cert.p12` | 相对于当前目录，推荐使用 |
| 绝对路径 | `/Users/user/certs/my_cert.p12` | 完整路径，任何目录都可运行 |
| 当前目录 | `my_cert.p12` | 证书在当前目录下 |

**推荐用法**：将证书放在 `cert/` 目录下，使用相对路径 `cert/your_cert.p12`

### 证书和环境验证
工具会自动验证：
- 证书格式和有效期
- 开发/生产环境匹配
- Topic提取和设置
- 网络连接和HTTP/2协议

### 常见错误处理
- **400**: 推送负载格式错误，检查JSON文件
- **403**: 证书或Topic错误
- **410**: 设备Token无效或过期
- **413**: 推送负载过大（最大4KB）

## 技术特性
- 仅支持.p12证书格式
- 仅支持JSON文件推送内容（更专业）
- 自动识别开发/生产环境
- 支持HTTP/2协议
- 现代化cryptography API
- 详细的错误处理和调试信息
- 自动证书验证和Topic提取

## 更新日志
- **v1.4.0 (当前版本)**: 删除test_connection.py，极简化到单一工具
- **v1.3.0**: 删除--message参数，仅支持JSON文件推送
- **v1.2.0**: 专注.p12证书支持，删除.cer证书代码
- **v1.1.0**: HTTP/2支持，现代化API
- **v1.0.0**: 基础APNs推送功能 