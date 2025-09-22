"""
测试用例集合 - 验证 Agent 在各种场景下的表现
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.agent import ReActAgent
from core.observer import AgentObserver
import json
import time


class AgentTestSuite:
    """Agent 测试套件"""
    
    def __init__(self):
        self.test_results = []
        self.observer = AgentObserver()
    
    def run_test(self, test_name: str, task: str, expected_success: bool = True, max_iterations: int = 10):
        """运行单个测试"""
        print(f"运行测试: {test_name}")
        print(f"任务: {task}")
        
        agent = ReActAgent(max_iterations=max_iterations, observer=self.observer)
        start_time = time.time()
        
        try:
            result = agent.execute_task(task)
            execution_time = time.time() - start_time
            
            test_result = {
                'test_name': test_name,
                'task': task,
                'expected_success': expected_success,
                'actual_success': result['success'],
                'passed': result['success'] == expected_success,
                'execution_time': execution_time,
                'iterations': result['iterations'],
                'trace_id': result.get('trace_id'),
                'error': result.get('error'),
                'result': result.get('result')
            }
            
            # 添加详细统计
            if 'statistics' in result:
                test_result['statistics'] = result['statistics']
            if 'decision_analysis' in result:
                test_result['decision_analysis'] = result['decision_analysis']
            if 'loops_detected' in result:
                test_result['loops_detected'] = result['loops_detected']
            
            self.test_results.append(test_result)
            
            status = "✓ PASS" if test_result['passed'] else "✗ FAIL"
            print(f"结果: {status} (成功: {result['success']}, 迭代: {result['iterations']}, 时间: {execution_time:.2f}s)")
            
            if not test_result['passed']:
                print(f"期望: {expected_success}, 实际: {result['success']}")
                if result.get('error'):
                    print(f"错误: {result['error']}")
            
            print("-" * 50)
            return test_result
            
        except Exception as e:
            print(f"测试异常: {e}")
            test_result = {
                'test_name': test_name,
                'task': task,
                'expected_success': expected_success,
                'actual_success': False,
                'passed': False,
                'execution_time': time.time() - start_time,
                'iterations': 0,
                'error': str(e)
            }
            self.test_results.append(test_result)
            print("✗ FAIL (异常)")
            print("-" * 50)
            return test_result
    
    def run_all_tests(self):
        """运行所有测试用例"""
        print("Agent 测试套件")
        print("=" * 60)
        
        # 数学计算测试
        self.run_test("简单加法", "Calculate 10 + 5", True)
        self.run_test("复杂表达式", "Calculate (15 * 3) + (20 / 4) - 2", True)
        self.run_test("数学函数", "Calculate sqrt(16) + log10(100)", True)
        self.run_test("无效表达式", "Calculate invalid_expression", False)
        
        # 搜索测试
        self.run_test("基础搜索", "Search for information about AI", True)
        self.run_test("Python搜索", "What is Python programming language", True)
        self.run_test("Agent搜索", "Find information about AI agents", True)
        
        # 文件操作测试
        self.run_test("写文件", "Write 'Hello World' to test.txt", True)
        self.run_test("读文件", "Read the content of README.md", True)
        self.run_test("列出文件", "List files in current directory", True)
        self.run_test("读取不存在文件", "Read nonexistent_file.txt", False)
        
        # 复合任务测试
        self.run_test("计算后搜索", "Calculate 7 * 8 and then search for information about the result", True, 15)
        self.run_test("多步骤任务", "Calculate 100 / 4, write the result to result.txt, then read it back", True, 20)
        
        # 边界情况测试
        self.run_test("空任务", "", False)
        self.run_test("模糊任务", "Do something useful", True)
        self.run_test("超长任务", "Calculate " + " + ".join([str(i) for i in range(100)]), False, 5)  # 应该超时
        
        # 错误恢复测试
        self.run_test("工具错误恢复", "Use invalid_tool and then calculate 5 + 5", True, 15)
        
        return self.generate_report()
    
    def generate_report(self):
        """生成测试报告"""
        print("\n" + "=" * 60)
        print("测试报告")
        print("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for t in self.test_results if t['passed'])
        failed_tests = total_tests - passed_tests
        
        print(f"总测试数: {total_tests}")
        print(f"通过: {passed_tests}")
        print(f"失败: {failed_tests}")
        print(f"通过率: {passed_tests/total_tests*100:.1f}%")
        
        # 执行统计
        total_time = sum(t['execution_time'] for t in self.test_results)
        avg_time = total_time / total_tests if total_tests > 0 else 0
        total_iterations = sum(t['iterations'] for t in self.test_results)
        avg_iterations = total_iterations / total_tests if total_tests > 0 else 0
        
        print(f"\n执行统计:")
        print(f"总执行时间: {total_time:.2f}秒")
        print(f"平均执行时间: {avg_time:.2f}秒")
        print(f"总迭代次数: {total_iterations}")
        print(f"平均迭代次数: {avg_iterations:.1f}")
        
        # 失败测试详情
        if failed_tests > 0:
            print(f"\n失败测试详情:")
            for test in self.test_results:
                if not test['passed']:
                    print(f"- {test['test_name']}: {test.get('error', '未知错误')}")
        
        # 性能分析
        print(f"\n性能分析:")
        successful_tests = [t for t in self.test_results if t['actual_success']]
        if successful_tests:
            # 效率评分分析
            efficiency_scores = []
            for test in successful_tests:
                if 'statistics' in test and 'efficiency_score' in test['statistics']:
                    efficiency_scores.append(test['statistics']['efficiency_score'])
            
            if efficiency_scores:
                avg_efficiency = sum(efficiency_scores) / len(efficiency_scores)
                print(f"平均效率评分: {avg_efficiency:.1f}/100")
            
            # 工具使用分析
            all_tools_used = set()
            for test in successful_tests:
                if 'decision_analysis' in test:
                    tools = test['decision_analysis'].get('tools_used', [])
                    all_tools_used.update(tools)
            
            print(f"使用的工具: {', '.join(all_tools_used) if all_tools_used else '无'}")
            
            # 循环检测
            loops_detected = sum(len(test.get('loops_detected', [])) for test in successful_tests)
            if loops_detected > 0:
                print(f"检测到循环: {loops_detected}个")
        
        # 保存详细报告
        report_data = {
            'summary': {
                'total_tests': total_tests,
                'passed_tests': passed_tests,
                'failed_tests': failed_tests,
                'pass_rate': passed_tests/total_tests*100 if total_tests > 0 else 0,
                'total_time': total_time,
                'avg_time': avg_time,
                'total_iterations': total_iterations,
                'avg_iterations': avg_iterations
            },
            'test_results': self.test_results,
            'timestamp': time.time()
        }
        
        with open('logs/test_report.json', 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n详细报告已保存到: logs/test_report.json")
        
        return report_data


def run_performance_benchmark():
    """性能基准测试"""
    print("\n" + "=" * 60)
    print("性能基准测试")
    print("=" * 60)
    
    suite = AgentTestSuite()
    
    # 不同复杂度的任务
    benchmark_tasks = [
        ("简单计算", "Calculate 2 + 2", 1),
        ("中等计算", "Calculate (10 * 5) + (20 / 4)", 2),
        ("复杂计算", "Calculate sqrt(144) + log10(1000) + sin(0)", 3),
        ("简单搜索", "Search for Python", 2),
        ("复合任务", "Calculate 6 * 7 and search for information about the result", 5),
    ]
    
    benchmark_results = []
    
    for task_name, task, expected_complexity in benchmark_tasks:
        print(f"\n基准测试: {task_name}")
        result = suite.run_test(f"Benchmark_{task_name}", task, True, 15)
        
        # 分析复杂度与性能的关系
        complexity_score = expected_complexity
        actual_iterations = result['iterations']
        execution_time = result['execution_time']
        
        efficiency = complexity_score / max(actual_iterations, 1)  # 避免除零
        speed = 1 / max(execution_time, 0.001)  # 避免除零
        
        benchmark_result = {
            'task_name': task_name,
            'expected_complexity': complexity_score,
            'actual_iterations': actual_iterations,
            'execution_time': execution_time,
            'efficiency': efficiency,
            'speed': speed
        }
        
        benchmark_results.append(benchmark_result)
        
        print(f"复杂度: {complexity_score}, 迭代: {actual_iterations}, 时间: {execution_time:.2f}s")
        print(f"效率: {efficiency:.2f}, 速度: {speed:.2f}")
    
    # 保存基准测试结果
    with open('logs/benchmark_results.json', 'w', encoding='utf-8') as f:
        json.dump(benchmark_results, f, indent=2, ensure_ascii=False)
    
    print(f"\n基准测试结果已保存到: logs/benchmark_results.json")


def main():
    """主测试函数"""
    # 确保日志目录存在
    os.makedirs('logs', exist_ok=True)
    
    # 运行测试套件
    suite = AgentTestSuite()
    report = suite.run_all_tests()
    
    # 运行性能基准测试
    run_performance_benchmark()
    
    print("\n" + "=" * 60)
    print("所有测试完成!")
    print("查看以下文件获取详细结果:")
    print("- logs/agent_traces.json (执行轨迹)")
    print("- logs/test_report.json (测试报告)")
    print("- logs/benchmark_results.json (性能基准)")


if __name__ == "__main__":
    main()
