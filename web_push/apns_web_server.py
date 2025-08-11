#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
APNs推送Web服务器
提供HTTP API接口供Web界面直接调用推送功能
"""

import json
import os
import sys
import tempfile
import traceback
from datetime import datetime
from typing import Dict, Any
from pathlib import Path
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
import base64

# 添加local_push目录到路径
sys.path.append(str(Path(__file__).parent.parent / "local_push"))

# 导入APNs推送模块
from apns_push_p12 import APNsPusher, APNsPushError

app = Flask(__name__)
CORS(app)  # 允许跨域请求

# 配置
UPLOAD_FOLDER = 'temp_certs'
ALLOWED_EXTENSIONS = {'p12'}
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# 确保上传目录存在
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """提供Web界面"""
    return send_from_directory('.', 'apns_web_ui.html')

@app.route('/api/push', methods=['POST'])
def push_notification():
    """
    推送通知API接口
    
    接收JSON数据:
    {
        "cert_data": "base64编码的证书文件内容",
        "cert_filename": "证书文件名",
        "cert_password": "证书密码",
        "device_token": "设备Token",
        "payload": "推送负载JSON对象",
        "priority": 推送优先级(1-10),
        "environment": "开发环境(development)或生产环境(production)",
        "collapse_id": "折叠ID(可选)"
    }
    """
    try:
        # 获取请求数据
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': '请求数据格式错误'
            }), 400
        
        # 验证必需参数
        required_fields = ['cert_data', 'cert_filename', 'device_token', 'payload']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({
                    'success': False,
                    'error': f'缺少必需参数: {field}'
                }), 400
        
        # 解码证书文件
        try:
            cert_data = base64.b64decode(data['cert_data'])
        except Exception as e:
            return jsonify({
                'success': False,
                'error': f'证书数据解码失败: {str(e)}'
            }), 400
        
        # 保存临时证书文件
        cert_filename = secure_filename(data['cert_filename'])
        if not allowed_file(cert_filename):
            return jsonify({
                'success': False,
                'error': '不支持的证书文件格式，请上传.p12文件'
            }), 400
        
        # 创建临时证书文件
        temp_cert_fd, temp_cert_path = tempfile.mkstemp(suffix='.p12', dir=UPLOAD_FOLDER)
        try:
            with os.fdopen(temp_cert_fd, 'wb') as f:
                f.write(cert_data)
            
            # 获取推送参数
            cert_password = data.get('cert_password', '')
            device_token = data['device_token']
            payload = data['payload']
            priority = data.get('priority', 10)
            environment = data.get('environment', 'development')
            collapse_id = data.get('collapse_id', None)
            
            # 验证payload是否为有效JSON
            if isinstance(payload, str):
                try:
                    payload = json.loads(payload)
                except json.JSONDecodeError:
                    return jsonify({
                        'success': False,
                        'error': 'Payload格式错误，必须是有效的JSON'
                    }), 400
            
            # 创建APNs推送器
            is_sandbox = environment == 'development'
            pusher = APNsPusher(temp_cert_path, cert_password, sandbox=is_sandbox)
            
            # 发送推送
            result = pusher.push_notification(
                device_token=device_token,
                payload=payload,
                priority=priority,
                collapse_id=collapse_id
            )
            
            # 格式化返回结果
            response_data = {
                'success': result['success'],
                'status_code': result['status_code'],
                'timestamp': result['timestamp'],
                'cert_info': pusher.cert_info,
                'push_params': {
                    'device_token': device_token[:8] + '...' + device_token[-8:],
                    'environment': '开发环境' if is_sandbox else '生产环境',
                    'priority': priority,
                    'collapse_id': collapse_id
                }
            }
            
            # 添加响应详情
            if 'response_body' in result:
                response_data['response_body'] = result['response_body']
            
            if 'response_headers' in result:
                response_data['apns_id'] = result['response_headers'].get('apns-id')
            
            # 如果推送失败，添加错误信息
            if not result['success']:
                if 'response_body' in result and isinstance(result['response_body'], dict):
                    response_data['error'] = result['response_body'].get('reason', 'Unknown error')
                else:
                    response_data['error'] = f'推送失败，状态码: {result["status_code"]}'
            
            return jsonify(response_data)
            
        finally:
            # 清理临时证书文件
            if os.path.exists(temp_cert_path):
                os.unlink(temp_cert_path)
                
    except APNsPushError as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400
        
    except Exception as e:
        print(f"推送处理异常: {str(e)}")
        print(traceback.format_exc())
        return jsonify({
            'success': False,
            'error': f'服务器内部错误: {str(e)}'
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.now().isoformat(),
        'service': 'APNs推送服务'
    })

if __name__ == '__main__':
    print("🚀 启动APNs推送Web服务...")
    print("📱 访问地址: http://localhost:5000")
    print("🔧 API接口: http://localhost:5000/api/push")
    print("❤️  健康检查: http://localhost:5000/api/health")
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=False  # 避免重复启动
    ) 