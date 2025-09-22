"""
基础 Agent 演示示例
展示 ReAct Agent 在不同任务场景下的执行过程
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.agent import ReActAgent
from core.observer import AgentObserver
import json


def demo_calculation_task():
    """演示数学计算任务"""
    print("=== 数学计算任务演示 ===")
    
    agent = ReActAgent()
    task = "Calculate the result of 15 * 8 + 32"
    
    print(f"任务: {task}")
    print("执行中...")
    
    result = agent.execute_task(task)
    
    print(f"执行结果: {result['success']}")
    if result['success']:
        print(f"答案: {result['result']}")
    else:
        print(f"错误: {result.get('error', result.get('result', 'Unknown error'))}")
    
    print(f"迭代次数: {result['iterations']}")
    print(f"轨迹ID: {result.get('trace_id', 'N/A')}")
    
    # 显示统计信息
    if 'statistics' in result:
        stats = result['statistics']
        print(f"执行时间: {stats['total_execution_time']:.2f}秒")
        print(f"Token使用: {stats['total_tokens']}")
        print(f"效率评分: {stats['efficiency_score']}")
    
    print("-" * 50)
    return result


def demo_search_task():
    """演示搜索任务"""
    print("=== 信息搜索任务演示 ===")
    
    agent = ReActAgent()
    task = "Search for information about Python programming language"
    
    print(f"任务: {task}")
    print("执行中...")
    
    result = agent.execute_task(task)
    
    print(f"执行结果: {result['success']}")
    if result['success']:
        print(f"结果: {result['result']}")
    else:
        print(f"错误: {result.get('error', result.get('result', 'Unknown error'))}")
    
    print(f"迭代次数: {result['iterations']}")
    
    # 显示决策分析
    if 'decision_analysis' in result:
        analysis = result['decision_analysis']
        print(f"推理比例: {analysis['reasoning_ratio']}")
        print(f"使用工具: {analysis['tools_used']}")
        print(f"决策一致性: {analysis['decision_consistency']}")
    
    print("-" * 50)
    return result


def demo_file_operation_task():
    """演示文件操作任务"""
    print("=== 文件操作任务演示 ===")
    
    agent = ReActAgent()
    task = "Write a simple greeting message to a file called hello.txt"
    
    print(f"任务: {task}")
    print("执行中...")
    
    result = agent.execute_task(task)
    
    print(f"执行结果: {result['success']}")
    if result['success']:
        print(f"结果: {result['result']}")
    else:
        print(f"错误: {result.get('error', result.get('result', 'Unknown error'))}")
    
    print(f"迭代次数: {result['iterations']}")
    
    # 检查循环检测
    if 'loops_detected' in result and result['loops_detected']:
        print(f"检测到循环: {len(result['loops_detected'])}个")
        for loop in result['loops_detected']:
            print(f"  - 模式: {loop['pattern']}, 置信度: {loop['confidence']}")
    
    print("-" * 50)
    return result


def demo_complex_task():
    """演示复合型任务"""
    print("=== 复合型任务演示 ===")
    
    agent = ReActAgent(max_iterations=15)
    task = "Calculate 25 * 4, then search for information about the result number"
    
    print(f"任务: {task}")
    print("执行中...")
    
    result = agent.execute_task(task)
    
    print(f"执行结果: {result['success']}")
    if result['success']:
        print(f"结果: {result['result']}")
    else:
        print(f"错误: {result.get('error', result.get('result', 'Unknown error'))}")
    
    print(f"迭代次数: {result['iterations']}")
    
    # 显示完整统计
    if 'statistics' in result:
        stats = result['statistics']
        print("\n详细统计:")
        for key, value in stats.items():
            print(f"  {key}: {value}")
    
    print("-" * 50)
    return result


def analyze_all_traces():
    """分析所有执行轨迹"""
    print("=== 轨迹分析 ===")
    
    try:
        with open('logs/agent_traces.json', 'r', encoding='utf-8') as f:
            traces = json.load(f)
        
        print(f"总轨迹数: {len(traces)}")
        
        successful_traces = [t for t in traces if t['success']]
        print(f"成功轨迹: {len(successful_traces)}")
        print(f"成功率: {len(successful_traces)/len(traces)*100:.1f}%")
        
        if traces:
            avg_steps = sum(len(t['steps']) for t in traces) / len(traces)
            avg_time = sum(t.get('total_execution_time', 0) for t in traces) / len(traces)
            total_tokens = sum(t['total_tokens'] for t in traces)
            
            print(f"平均步骤数: {avg_steps:.1f}")
            print(f"平均执行时间: {avg_time:.2f}秒")
            print(f"总Token消耗: {total_tokens}")
        
    except FileNotFoundError:
        print("未找到轨迹文件")
    except Exception as e:
        print(f"分析错误: {e}")
    
    print("-" * 50)


def main():
    """主演示函数"""
    print("ReAct Agent 执行引擎演示")
    print("=" * 60)
    
    # 确保日志目录存在
    os.makedirs('logs', exist_ok=True)
    
    # 运行各种任务演示
    results = []
    
    try:
        results.append(demo_calculation_task())
        results.append(demo_search_task())
        results.append(demo_file_operation_task())
        results.append(demo_complex_task())
        
        # 分析所有轨迹
        analyze_all_traces()
        
        print("\n=== 演示总结 ===")
        successful = sum(1 for r in results if r['success'])
        print(f"总任务数: {len(results)}")
        print(f"成功任务: {successful}")
        print(f"成功率: {successful/len(results)*100:.1f}%")
        
        total_iterations = sum(r['iterations'] for r in results)
        print(f"总迭代次数: {total_iterations}")
        print(f"平均迭代次数: {total_iterations/len(results):.1f}")
        
        print("\n轨迹文件已保存到: logs/agent_traces.json")
        print("可以使用可视化工具查看详细分析结果")
        
    except Exception as e:
        print(f"演示过程中出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
