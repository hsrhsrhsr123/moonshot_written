"""
辅助工具函数
"""
import json
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
import time


def ensure_directory(path: str):
    """确保目录存在"""
    os.makedirs(path, exist_ok=True)


def save_json(data: Any, filepath: str, indent: int = 2):
    """保存数据到JSON文件"""
    ensure_directory(os.path.dirname(filepath))
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=indent, ensure_ascii=False)


def load_json(filepath: str) -> Optional[Any]:
    """从JSON文件加载数据"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return None


def format_timestamp(timestamp: float) -> str:
    """格式化时间戳"""
    return datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')


def calculate_statistics(traces: List[Dict[str, Any]]) -> Dict[str, Any]:
    """计算轨迹统计信息"""
    if not traces:
        return {}
    
    total_traces = len(traces)
    successful_traces = sum(1 for t in traces if t.get('success', False))
    
    total_steps = sum(len(t.get('steps', [])) for t in traces)
    total_time = sum(t.get('total_execution_time', 0) for t in traces)
    total_tokens = sum(t.get('total_tokens', 0) for t in traces)
    
    return {
        'total_traces': total_traces,
        'successful_traces': successful_traces,
        'success_rate': successful_traces / total_traces * 100,
        'total_steps': total_steps,
        'avg_steps_per_trace': total_steps / total_traces,
        'total_execution_time': total_time,
        'avg_execution_time': total_time / total_traces,
        'total_tokens': total_tokens,
        'avg_tokens_per_trace': total_tokens / total_traces
    }


def export_trace_summary(traces: List[Dict[str, Any]], output_file: str):
    """导出轨迹摘要"""
    summary_data = []
    
    for trace in traces:
        summary = {
            'trace_id': trace.get('trace_id'),
            'task': trace.get('task', '')[:100],  # 截断长任务描述
            'success': trace.get('success', False),
            'steps_count': len(trace.get('steps', [])),
            'execution_time': trace.get('total_execution_time', 0),
            'tokens_used': trace.get('total_tokens', 0),
            'api_calls': trace.get('total_api_calls', 0),
            'start_time': format_timestamp(trace.get('start_time', 0)),
            'end_time': format_timestamp(trace.get('end_time', 0)) if trace.get('end_time') else None
        }
        summary_data.append(summary)
    
    save_json(summary_data, output_file)
    return summary_data


class PerformanceProfiler:
    """性能分析器"""
    
    def __init__(self):
        self.start_times = {}
        self.profiles = {}
    
    def start(self, name: str):
        """开始计时"""
        self.start_times[name] = time.time()
    
    def end(self, name: str):
        """结束计时"""
        if name in self.start_times:
            duration = time.time() - self.start_times[name]
            if name not in self.profiles:
                self.profiles[name] = []
            self.profiles[name].append(duration)
            del self.start_times[name]
            return duration
        return 0
    
    def get_stats(self, name: str) -> Dict[str, float]:
        """获取统计信息"""
        if name not in self.profiles or not self.profiles[name]:
            return {}
        
        times = self.profiles[name]
        return {
            'count': len(times),
            'total': sum(times),
            'average': sum(times) / len(times),
            'min': min(times),
            'max': max(times)
        }
    
    def get_all_stats(self) -> Dict[str, Dict[str, float]]:
        """获取所有统计信息"""
        return {name: self.get_stats(name) for name in self.profiles.keys()}


def validate_trace_data(trace: Dict[str, Any]) -> List[str]:
    """验证轨迹数据完整性"""
    errors = []
    
    # 检查必需字段
    required_fields = ['trace_id', 'task', 'start_time', 'steps']
    for field in required_fields:
        if field not in trace:
            errors.append(f"Missing required field: {field}")
    
    # 检查步骤数据
    if 'steps' in trace:
        for i, step in enumerate(trace['steps']):
            step_required = ['step_id', 'step_type', 'timestamp', 'input_data', 'output_data']
            for field in step_required:
                if field not in step:
                    errors.append(f"Step {i}: Missing required field: {field}")
    
    # 检查时间戳逻辑
    if 'start_time' in trace and 'end_time' in trace and trace['end_time']:
        if trace['end_time'] < trace['start_time']:
            errors.append("End time is before start time")
    
    return errors
