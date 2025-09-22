# Agent 执行引擎使用指南

## 快速开始

### 1. 环境准备

```bash
# 克隆项目
git clone <repository-url>
cd agent-execution-engine

# 安装依赖
pip install -r requirements.txt

# 配置环境变量（可选）
cp env.example .env
# 编辑 .env 文件设置 API 密钥等配置
```

### 2. 运行基础示例

```bash
# 运行基础 Agent 演示
python examples/basic_agent.py

# 运行完整测试套件
python examples/test_cases.py

# 启动可视化分析工具
python dashboard/app.py
```

### 3. 查看结果

执行后会生成以下文件：
- `logs/agent_traces.json` - 详细的执行轨迹
- `logs/test_report.json` - 测试报告
- `logs/benchmark_results.json` - 性能基准数据

访问 http://localhost:8050 查看可视化分析界面。

## 核心 API 使用

### 创建和配置 Agent

```python
from core.agent import ReActAgent
from core.observer import AgentObserver

# 创建观测器
observer = AgentObserver(log_file="my_traces.json")

# 创建 Agent
agent = ReActAgent(
    model_name="gpt-3.5-turbo",  # 模型名称
    max_iterations=10,           # 最大迭代次数
    timeout=30,                  # 超时时间（秒）
    observer=observer            # 观测器实例
)

# 执行任务
result = agent.execute_task("Calculate 15 * 8 + 32")

# 查看结果
print(f"Success: {result['success']}")
print(f"Result: {result.get('result', 'N/A')}")
print(f"Iterations: {result['iterations']}")
```

### 添加自定义工具

```python
from core.tools import Tool

class CustomTool(Tool):
    def __init__(self):
        super().__init__(
            name="custom_tool",
            description="这是一个自定义工具的描述"
        )
    
    def execute(self, **kwargs):
        # 实现你的工具逻辑
        return {
            "success": True,
            "result": "自定义工具执行结果"
        }

# 注册工具
agent.tool_registry.register_tool(CustomTool())
```

### 分析执行轨迹

```python
from core.observer import AgentObserver
import json

# 加载轨迹数据
with open('logs/agent_traces.json', 'r') as f:
    traces = json.load(f)

observer = AgentObserver()

for trace_data in traces:
    # 重建轨迹对象（简化示例）
    trace = AgentTrace(**trace_data)
    
    # 获取统计信息
    stats = observer.get_trace_statistics(trace)
    print(f"效率评分: {stats['efficiency_score']}")
    
    # 检测循环
    loops = observer.detect_loops(trace)
    print(f"检测到 {len(loops)} 个循环")
    
    # 分析决策质量
    decision = observer.analyze_decision_quality(trace)
    print(f"推理比例: {decision['reasoning_ratio']}")
```

## 任务类型示例

### 数学计算任务

```python
# 基础计算
agent.execute_task("Calculate 25 * 4")

# 复杂表达式
agent.execute_task("Calculate sqrt(144) + log10(1000)")

# 多步计算
agent.execute_task("Calculate (15 + 25) * 2 and then divide by 4")
```

### 信息搜索任务

```python
# 基础搜索
agent.execute_task("Search for information about Python")

# 问答形式
agent.execute_task("What is artificial intelligence?")

# 特定主题
agent.execute_task("Find information about ReAct agents")
```

### 文件操作任务

```python
# 写文件
agent.execute_task("Write 'Hello World' to greeting.txt")

# 读文件
agent.execute_task("Read the content of README.md")

# 列出文件
agent.execute_task("List all files in the current directory")
```

### 复合任务

```python
# 计算后搜索
agent.execute_task("Calculate 7 * 8 and then search for information about the result")

# 多步骤文件操作
agent.execute_task("Calculate 100 / 4, write the result to result.txt, then read it back")
```

## 可视化分析工具使用

### 启动分析界面

```bash
python dashboard/app.py
```

### 主要功能

1. **轨迹选择**: 从下拉菜单选择要分析的执行轨迹
2. **概览统计**: 查看任务基本信息和性能指标
3. **执行时间线**: 可视化显示完整的执行过程
4. **步骤分析**: 分析不同步骤类型的分布和执行时间
5. **决策质量**: 评估 Agent 的推理和决策能力
6. **详细信息**: 查看每个步骤的输入输出数据

### 分析指标说明

- **效率评分**: 0-100 分，综合考虑执行时间、步骤数量、错误次数
- **推理比例**: 推理步骤占总步骤的比例，反映思考深度
- **工具多样性**: 使用的不同工具数量，反映解决问题的全面性
- **决策一致性**: 步骤转换的规律性，反映执行逻辑的连贯性

## 性能优化建议

### 1. 任务设计

```python
# 好的任务描述
"Calculate the square root of 144"

# 避免模糊描述
"Do something with numbers"
```

### 2. 迭代次数控制

```python
# 简单任务
agent = ReActAgent(max_iterations=5)

# 复杂任务
agent = ReActAgent(max_iterations=15)
```

### 3. 超时设置

```python
# 快速响应场景
agent = ReActAgent(timeout=10)

# 复杂分析场景
agent = ReActAgent(timeout=60)
```

## 故障排除

### 常见问题

1. **执行失败**
   - 检查任务描述是否清晰
   - 确认所需工具是否可用
   - 查看错误日志了解具体原因

2. **性能问题**
   - 适当调整 `max_iterations` 参数
   - 检查是否出现循环执行
   - 分析轨迹数据找出瓶颈

3. **可视化问题**
   - 确认端口 8050 未被占用
   - 检查轨迹文件是否存在
   - 验证数据格式是否正确

### 调试技巧

```python
# 启用详细日志
import logging
logging.basicConfig(level=logging.DEBUG)

# 检查轨迹数据
with open('logs/agent_traces.json', 'r') as f:
    traces = json.load(f)
    print(f"共有 {len(traces)} 条轨迹")

# 分析失败案例
failed_traces = [t for t in traces if not t['success']]
for trace in failed_traces:
    print(f"失败任务: {trace['task']}")
    print(f"错误信息: {trace.get('error_message', 'N/A')}")
```

## 扩展开发

### 添加新工具

1. 继承 `Tool` 基类
2. 实现 `execute` 方法
3. 注册到工具注册表

```python
class WeatherTool(Tool):
    def __init__(self):
        super().__init__(
            name="weather",
            description="获取天气信息。输入: city (城市名)"
        )
    
    def execute(self, city: str):
        # 模拟天气查询
        return {
            "success": True,
            "city": city,
            "weather": "晴天",
            "temperature": "25°C"
        }

# 注册工具
agent.tool_registry.register_tool(WeatherTool())
```

### 自定义观测指标

```python
class CustomObserver(AgentObserver):
    def calculate_custom_metric(self, trace):
        # 实现自定义指标计算
        return custom_score
    
    def log_custom_event(self, event_data):
        # 记录自定义事件
        pass
```

### 扩展可视化组件

```python
# 在 dashboard/components/ 目录下添加新组件
def create_custom_chart(trace_data):
    # 使用 Plotly 创建自定义图表
    fig = go.Figure(...)
    return fig
```

## 最佳实践

1. **任务描述要清晰具体**
2. **合理设置超时和迭代次数**
3. **定期分析执行轨迹优化性能**
4. **使用可视化工具辅助调试**
5. **根据需求扩展工具集合**

---

更多详细信息请参考 [技术报告](TECHNICAL_REPORT.md) 和项目源码。
