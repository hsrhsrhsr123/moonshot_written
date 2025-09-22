#!/usr/bin/env python3
"""
Agent 执行引擎演示启动脚本
"""
import os
import sys
import argparse
import subprocess


def run_basic_demo():
    """运行基础演示"""
    print("🚀 启动基础 Agent 演示...")
    os.system("python examples/basic_agent.py")


def run_test_suite():
    """运行测试套件"""
    print("🧪 启动测试套件...")
    os.system("python examples/test_cases.py")


def run_dashboard():
    """启动可视化分析工具"""
    print("📊 启动可视化分析工具...")
    print("访问地址: http://localhost:8050")
    os.system("python dashboard/app.py")


def install_dependencies():
    """安装依赖"""
    print("📦 安装项目依赖...")
    os.system("pip install -r requirements.txt")


def show_help():
    """显示帮助信息"""
    help_text = """
🤖 Agent 执行引擎 - 使用指南

可用命令:
  demo        - 运行基础演示
  test        - 运行测试套件
  dashboard   - 启动可视化分析工具
  install     - 安装项目依赖
  help        - 显示此帮助信息

示例:
  python run_demo.py demo
  python run_demo.py test
  python run_demo.py dashboard

更多信息请查看:
  - README.md - 项目概述
  - TECHNICAL_REPORT.md - 技术报告
  - USAGE_GUIDE.md - API使用指南
  - WEB_DASHBOARD_GUIDE.md - 网页可视化工具操作说明
"""
    print(help_text)


def main():
    """主函数"""
    if len(sys.argv) < 2:
        show_help()
        return
    
    command = sys.argv[1].lower()
    
    # 确保日志目录存在
    os.makedirs('logs', exist_ok=True)
    
    if command == 'demo':
        run_basic_demo()
    elif command == 'test':
        run_test_suite()
    elif command == 'dashboard':
        run_dashboard()
    elif command == 'install':
        install_dependencies()
    elif command == 'help' or command == '-h' or command == '--help':
        show_help()
    else:
        print(f"❌ 未知命令: {command}")
        show_help()


if __name__ == "__main__":
    main()
