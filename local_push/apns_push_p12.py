#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
APNs推送工具 - Python版本 (支持.p12证书)
基于原SmartPush项目的Python实现
支持.p12证书文件（包含私钥）、开发/生产环境、JSON推送数据
"""

import json
import ssl
import tempfile
import os
import argparse
from datetime import datetime, timezone
from typing import Optional, Dict, Any, Tuple
from cryptography import x509
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.serialization import pkcs12
import httpx

class APNsPushError(Exception):
    """APNs推送异常"""
    pass

class APNsPusher:
    """APNs推送器 - 支持.p12证书"""
    
    # APNs服务器地址
    APNS_SANDBOX_HOST = "api.sandbox.push.apple.com"
    APNS_PRODUCTION_HOST = "api.push.apple.com"
    
    def __init__(self, cert_path: str, cert_password: str = "", sandbox: bool = True):
        """
        初始化APNs推送器
        
        Args:
            cert_path: .p12证书文件路径
            cert_password: 证书密码
            sandbox: 是否使用沙箱环境，True为开发环境，False为生产环境
        """
        self.cert_path = cert_path
        self.cert_password = cert_password
        self.sandbox = sandbox
        self.host = self.APNS_SANDBOX_HOST if sandbox else self.APNS_PRODUCTION_HOST
        self.cert_info = None
        self.temp_cert_file = None
        self.temp_key_file = None
        
        # 验证并处理证书文件
        self._process_certificate()
        
    def _process_certificate(self):
        """处理证书文件"""
        if not os.path.exists(self.cert_path):
            raise APNsPushError(f"证书文件不存在: {self.cert_path}")
        
        try:
            with open(self.cert_path, 'rb') as f:
                cert_data = f.read()
            
            # 尝试解析p12文件
            try:
                private_key, certificate, additional_certs = pkcs12.load_key_and_certificates(
                    cert_data, 
                    self.cert_password.encode() if self.cert_password else None,
                    default_backend()
                )
            except Exception as e:
                raise APNsPushError(f"无法解析.p12文件，请检查文件格式和密码: {str(e)}")
            
            if not certificate:
                raise APNsPushError("证书文件中没有找到有效的证书")
            
            if not private_key:
                raise APNsPushError("证书文件中没有找到私钥")
            
            # 获取证书信息
            subject = certificate.subject
            subject_name = ""
            for attribute in subject:
                if attribute.oid._name == 'commonName':
                    subject_name = attribute.value
                    break
            
            # 验证是否为推送证书
            if not self._is_push_certificate(subject_name):
                raise APNsPushError(f"不是有效的推送证书: {subject_name}")
            
            # 获取Topic Name
            topic_name = self._extract_topic_name(certificate)
            
            # 检查证书有效期 - 兼容不同版本的cryptography库
            try:
                # 尝试使用新的UTC时间API (cryptography >= 42.0.0)
                cert_expiry = certificate.not_valid_after_utc
                now_utc = datetime.now(timezone.utc)
            except AttributeError:
                # 回退到旧的API (cryptography < 42.0.0)
                cert_expiry = certificate.not_valid_after
                now_utc = datetime.now()
                # 如果证书时间没有时区信息，假设为UTC
                if cert_expiry.tzinfo is None:
                    cert_expiry = cert_expiry.replace(tzinfo=timezone.utc)
                if now_utc.tzinfo is None:
                    now_utc = now_utc.replace(tzinfo=timezone.utc)
            
            if cert_expiry < now_utc:
                raise APNsPushError(f"证书已过期: {cert_expiry}")
            
            self.cert_info = {
                'subject': subject_name,
                'topic': topic_name,
                'expires': cert_expiry,
                'is_sandbox': 'Development' in subject_name or 'Sandbox' in subject_name
            }
            
            # 创建临时的PEM格式证书和私钥文件
            self._create_temp_files(certificate, private_key)
            
            print(f"✅ 证书处理成功")
            print(f"   证书名称: {subject_name}")
            print(f"   Topic: {topic_name}")
            print(f"   过期时间: {cert_expiry}")
            print(f"   环境: {'开发' if self.cert_info['is_sandbox'] else '生产'}")
            
        except APNsPushError:
            raise
        except Exception as e:
            raise APNsPushError(f"证书处理失败: {str(e)}")
    
    def _create_temp_files(self, certificate: x509.Certificate, private_key) -> None:
        """创建临时的PEM格式证书和私钥文件"""
        try:
            # 创建临时证书文件
            cert_fd, self.temp_cert_file = tempfile.mkstemp(suffix='.pem')
            with os.fdopen(cert_fd, 'wb') as f:
                f.write(certificate.public_bytes(serialization.Encoding.PEM))
            
            # 创建临时私钥文件
            key_fd, self.temp_key_file = tempfile.mkstemp(suffix='.pem')
            with os.fdopen(key_fd, 'wb') as f:
                f.write(private_key.private_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PrivateFormat.PKCS8,
                    encryption_algorithm=serialization.NoEncryption()
                ))
            
        except Exception as e:
            self._cleanup_temp_files()
            raise APNsPushError(f"创建临时文件失败: {str(e)}")
    
    def _cleanup_temp_files(self):
        """清理临时文件"""
        if self.temp_cert_file and os.path.exists(self.temp_cert_file):
            os.unlink(self.temp_cert_file)
        if self.temp_key_file and os.path.exists(self.temp_key_file):
            os.unlink(self.temp_key_file)
    
    def _is_push_certificate(self, subject_name: str) -> bool:
        """检查是否为推送证书"""
        push_identifiers = [
            "Apple Development IOS Push Services:",
            "Apple Production IOS Push Services:", 
            "Apple Development Mac Push Services:",
            "Apple Production Mac Push Services:",
            "Apple Push Services:",
            "Apple Sandbox Push Services:",
            "Website Push ID:",
            "VoIP Services:",
            "WatchKit Services:"
        ]
        
        return any(identifier in subject_name for identifier in push_identifiers)
    
    def _extract_topic_name(self, cert: x509.Certificate) -> str:
        """从证书中提取Topic名称"""
        try:
            # 尝试从证书扩展中获取Topic
            try:
                for ext in cert.extensions:
                    if ext.oid._name == 'subjectAltName':
                        for name in ext.value:
                            if hasattr(name, 'value') and '.' in name.value:
                                return name.value
            except:
                pass
            
            # 如果没有找到，尝试从Subject CN中提取
            subject_name = ""
            for attribute in cert.subject:
                if attribute.oid._name == 'commonName':
                    subject_name = attribute.value
                    break
            
            # 从证书名称中提取Bundle ID
            if ':' in subject_name:
                return subject_name.split(':')[-1].strip()
            
            return ""
        except:
            return ""
    
    def push_notification(self, device_token: str, payload: Dict[Any, Any], 
                         priority: int = 10, collapse_id: str = None, 
                         push_type: str = "alert") -> Dict[str, Any]:
        """
        发送推送通知
        
        Args:
            device_token: 设备Token
            payload: 推送负载数据
            priority: 推送优先级 (1-10)
            collapse_id: 折叠ID（可选）
            push_type: 推送类型 (alert, background, voip, etc.)
            
        Returns:
            推送结果
        """
        # 清理device token
        device_token = device_token.replace(" ", "").replace("-", "").replace("<", "").replace(">", "")
        
        # 构建URL
        url = f"https://{self.host}/3/device/{device_token}"
        
        # 准备Headers
        headers = {
            'Content-Type': 'application/json',
            'apns-priority': str(priority),
            'apns-push-type': push_type
        }
        
        # 添加Topic（如果有）
        if self.cert_info and self.cert_info['topic']:
            headers['apns-topic'] = self.cert_info['topic']
        
        # 添加折叠ID（如果有）
        if collapse_id:
            headers['apns-collapse-id'] = collapse_id
        
        # 转换payload为JSON
        try:
            payload_json = json.dumps(payload, ensure_ascii=False)
        except Exception as e:
            raise APNsPushError(f"Payload序列化失败: {str(e)}")
        
        print(f"📱 发送推送...")
        print(f"   目标: {device_token[:8]}...{device_token[-8:]}")
        print(f"   环境: {'开发' if self.sandbox else '生产'}")
        print(f"   优先级: {priority}")
        print(f"   Payload: {payload_json}")
        
        try:
            # 使用httpx发送HTTP/2请求
            with httpx.Client(
                http2=True,
                cert=(self.temp_cert_file, self.temp_key_file),
                timeout=30.0,
                verify=True
            ) as client:
                response = client.post(
                    url,
                    headers=headers,
                    content=payload_json.encode('utf-8')
                )
            
            # 解析响应
            result = {
                'status_code': response.status_code,
                'success': response.status_code == 200,
                'response_headers': dict(response.headers),
                'timestamp': datetime.now().isoformat()
            }
            
            if response.content:
                try:
                    result['response_body'] = response.json()
                except:
                    result['response_body'] = response.text
            
            # 处理响应
            if response.status_code == 200:
                print("✅ 推送发送成功!")
                if 'apns-id' in response.headers:
                    print(f"   APNs ID: {response.headers['apns-id']}")
            else:
                print(f"❌ 推送发送失败: {response.status_code}")
                if response.content:
                    try:
                        error_data = response.json()
                        print(f"   错误原因: {error_data.get('reason', 'Unknown')}")
                    except:
                        print(f"   错误详情: {response.text}")
            
            return result
            
        except httpx.RequestError as e:
            raise APNsPushError(f"网络请求失败: {str(e)}")
        except Exception as e:
            raise APNsPushError(f"推送失败: {str(e)}")
    
    def __del__(self):
        """析构函数 - 清理临时文件"""
        self._cleanup_temp_files()

def load_payload_from_file(file_path: str) -> Dict[str, Any]:
    """从文件加载推送负载"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        raise APNsPushError(f"加载Payload文件失败: {str(e)}")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="APNs推送工具 - Python版本 (支持.p12证书)")
    parser.add_argument("--cert", required=True, help="推送证书文件路径 (.p12)")
    parser.add_argument("--password", default="", help="证书密码")
    parser.add_argument("--token", required=True, help="设备Token")
    parser.add_argument("--payload", required=True, help="推送负载JSON文件路径")
    parser.add_argument("--priority", type=int, default=10, choices=[1, 5, 10], help="推送优先级")
    parser.add_argument("--production", action="store_true", help="使用生产环境（默认为开发环境）")
    parser.add_argument("--collapse-id", help="折叠ID")
    parser.add_argument("--push-type", default="alert", help="推送类型")
    
    args = parser.parse_args()
    
    try:
        # 创建推送器
        pusher = APNsPusher(args.cert, args.password, sandbox=not args.production)
        
        # 从JSON文件加载推送负载
        payload = load_payload_from_file(args.payload)
        
        # 发送推送
        result = pusher.push_notification(
            device_token=args.token,
            payload=payload,
            priority=args.priority,
            collapse_id=args.collapse_id,
            push_type=args.push_type
        )
        
        print(f"\n📊 推送结果:")
        print(f"   状态码: {result['status_code']}")
        print(f"   成功: {result['success']}")
        print(f"   时间: {result['timestamp']}")
        
    except APNsPushError as e:
        print(f"❌ 错误: {e}")
        return 1
    except Exception as e:
        print(f"❌ 未知错误: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main()) 