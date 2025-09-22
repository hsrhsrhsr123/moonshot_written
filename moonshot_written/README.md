# Agent 执行引擎 - ReAct 模式实现与深度观测

## 项目简介

这是一个从零实现的 AI Agent 执行引擎，采用 ReAct (Reasoning + Acting) 模式，重点关注执行过程的可观测性和分析能力。项目实现了完整的 Agent 执行循环，并提供了全面的轨迹分析和可视化工具。

## 核心特性

### 🤖 ReAct Agent 引擎
- 完整的思考-行动-观察循环
- 支持多种工具调用（搜索、计算、文件操作等）
- 智能的任务规划和策略调整
- 代码量控制在 200-500 行以内

### 📊 深度执行观测
- **轨迹捕获**：记录每一步的输入、输出、耗时、状态变化
- **决策分析**：分析 Agent 如何选择工具、制定计划、调整策略
- **性能画像**：Token 消耗、API 调用次数、执行效率等指标
- **错误诊断**：异常情况的完整上下文和恢复路径

### 🎯 可视化分析工具
- 交互式执行轨迹可视化
- 实时调试界面
- 多维度数据统计分析
- 轨迹搜索、过滤、对比功能

## 快速开始

### 1. 环境配置

```bash
# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp env.example .env
# 编辑 .env 文件，填入你的 OpenAI API Key
```

### 2. 运行 Agent

```bash
# 运行基础 Agent 示例
python examples/basic_agent.py

# 启动可视化分析工具
python dashboard/app.py
```

### 3. 查看结果

- Agent 执行日志：`logs/agent_traces.json`
- 可视化界面：http://localhost:8050

## 项目结构

```
agent_engine/
├── core/                   # 核心引擎
│   ├── agent.py           # ReAct Agent 实现
│   ├── tools.py           # 工具集合
│   └── observer.py        # 观测系统
├── dashboard/             # 可视化分析
│   ├── app.py            # Dash 应用
│   └── components/       # UI 组件
├── examples/             # 示例和测试
│   ├── basic_agent.py    # 基础示例
│   └── test_cases.py     # 测试用例
├── logs/                 # 日志和轨迹数据
└── utils/               # 工具函数
```

## 技术亮点

1. **原创实现**：不依赖现有 Agent 框架，从零构建核心逻辑
2. **深度观测**：全方位记录和分析 Agent 执行过程
3. **可视化分析**：直观展示 Agent 的思维和决策过程
4. **性能优化**：Token 使用效率和执行效果的平衡
5. **错误处理**：完善的异常检测和恢复机制

## 核心算法

### ReAct 循环
```
1. Reasoning: 基于当前状态和历史，制定下一步计划
2. Acting: 选择并执行相应的工具
3. Observing: 分析执行结果，更新状态
4. 重复直到任务完成或达到最大迭代次数
```

### 观测指标
- **效率指标**：Token 消耗、API 调用次数、执行时间
- **质量指标**：任务完成率、推理准确性、工具选择合理性
- **行为模式**：循环检测、策略调整、错误恢复

## 演示案例

项目包含多个演示案例，展示 Agent 在不同场景下的表现：
- 数学计算问题
- 信息搜索任务
- 文件操作任务
- 复合型任务

每个案例都有完整的执行轨迹记录和分析报告。

## 技术报告

详细的技术报告包含：
- Agent 架构设计思路
- ReAct 模式实现细节
- 观测系统设计原理
- 性能优化策略
- 实验结果分析
- 未来改进方向

## 📚 文档导航

- **[README.md](README.md)** - 项目概述和快速开始
- **[TECHNICAL_REPORT.md](TECHNICAL_REPORT.md)** - 详细技术报告
- **[USAGE_GUIDE.md](USAGE_GUIDE.md)** - API使用指南
- **[WEB_DASHBOARD_GUIDE.md](WEB_DASHBOARD_GUIDE.md)** - 网页可视化工具操作说明
- **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - 项目完成总结
- **[CHECKLIST.md](CHECKLIST.md)** - 项目完成度检查

---

*这个项目是对 AI Agent 执行机制的深度探索，重点关注可观测性和分析能力，为 Agent 系统的优化和调试提供了强有力的工具。*
