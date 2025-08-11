#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
APNs推送Web服务启动脚本
自动检查依赖并启动Web服务器
"""

import sys
import subprocess
import os
import webbrowser
import threading
import time
from pathlib import Path

def check_python_version():
    """检查Python版本"""
    if sys.version_info < (3, 7):
        print("❌ 错误: 需要Python 3.7或更高版本")
        print(f"   当前版本: Python {sys.version}")
        return False
    print(f"✅ Python版本检查通过: {sys.version}")
    return True

def install_dependencies():
    """安装依赖包"""
    print("📦 正在检查和安装依赖包...")
    
    try:
        # 检查requirements.txt是否存在
        requirements_file = Path(__file__).parent / "requirements.txt"
        if not requirements_file.exists():
            print("❌ 错误: requirements.txt文件不存在")
            return False
        
        # 安装依赖
        result = subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", str(requirements_file)
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            print("❌ 依赖安装失败:")
            print(result.stderr)
            return False
        
        print("✅ 依赖安装完成")
        return True
        
    except Exception as e:
        print(f"❌ 安装依赖时出错: {str(e)}")
        return False

def check_dependencies():
    """检查关键依赖是否可用"""
    required_packages = ['flask', 'flask_cors', 'httpx', 'cryptography']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package} 已安装")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} 未安装")
    
    return len(missing_packages) == 0, missing_packages

def start_server():
    """启动Web服务器"""
    try:
        print("\n🚀 启动APNs推送Web服务...")
        
        # 切换到脚本目录
        script_dir = Path(__file__).parent
        os.chdir(script_dir)
        
        # 启动服务器
        from apns_web_server import app
        
        # 在非调试模式下启动，避免线程冲突
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=False,
            use_reloader=False
        )
        
    except ImportError as e:
        print(f"❌ 导入错误: {str(e)}")
        print("   请确保所有依赖都已正确安装")
        return False
    except Exception as e:
        print(f"❌ 启动服务器失败: {str(e)}")
        return False

def open_browser_after_delay():
    """延迟打开浏览器"""
    print("🌐 准备自动打开浏览器...")
    time.sleep(3)  # 等待服务器完全启动
    
    try:
        webbrowser.open("http://localhost:5000")
        print("✅ 浏览器已自动打开: http://localhost:5000")
        print("   如未自动打开，请手动复制上方链接到浏览器")
    except Exception as e:
        print(f"❌ 无法自动打开浏览器: {str(e)}")
        print("   请手动在浏览器中访问: http://localhost:5000")

def main():
    """主函数"""
    print("=" * 50)
    print("🍎 APNs推送工具 - Web服务启动器")
    print("=" * 50)
    
    # 检查Python版本
    if not check_python_version():
        input("\n按回车键退出...")
        return 1
    
    # 检查依赖
    deps_ok, missing = check_dependencies()
    
    if not deps_ok:
        print(f"\n📦 发现缺失依赖: {', '.join(missing)}")
        response = input("是否自动安装依赖? (y/n): ").lower().strip()
        
        if response in ['y', 'yes', '是']:
            if not install_dependencies():
                input("\n按回车键退出...")
                return 1
        else:
            print("请手动安装依赖后重试:")
            print("pip install -r requirements.txt")
            input("\n按回车键退出...")
            return 1
    
    # 再次检查依赖
    deps_ok, missing = check_dependencies()
    if not deps_ok:
        print(f"❌ 依赖仍然缺失: {', '.join(missing)}")
        input("\n按回车键退出...")
        return 1
    
    print("\n" + "=" * 50)
    print("🎉 所有检查通过，正在启动服务...")
    print("📱 Web界面地址: http://localhost:5000")
    print("🔧 API接口地址: http://localhost:5000/api/push")
    print("💡 按 Ctrl+C 停止服务")
    print("=" * 50)
    
    try:
        # 在后台线程中打开浏览器
        browser_thread = threading.Thread(target=open_browser_after_delay)
        browser_thread.daemon = True  # 设为守护线程
        browser_thread.start()
        
        # 主线程启动Web服务器
        start_server()
        
    except KeyboardInterrupt:
        print("\n\n👋 服务已停止")
        return 0
    except Exception as e:
        print(f"\n❌ 服务运行出错: {str(e)}")
        input("\n按回车键退出...")
        return 1

if __name__ == "__main__":
    exit(main()) 