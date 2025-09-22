"""
执行观测系统 - 深度记录和分析 Agent 执行过程
"""
import json
import time
from datetime import datetime
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from enum import Enum
import uuid


class StepType(Enum):
    """执行步骤类型"""
    REASONING = "reasoning"
    ACTING = "acting"
    OBSERVING = "observing"
    ERROR = "error"
    COMPLETION = "completion"


@dataclass
class ExecutionStep:
    """单个执行步骤的记录"""
    step_id: str
    step_type: StepType
    timestamp: float
    input_data: Dict[str, Any]
    output_data: Dict[str, Any]
    execution_time: float
    token_usage: Optional[Dict[str, int]] = None
    error: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        result = asdict(self)
        result['step_type'] = self.step_type.value
        result['timestamp_str'] = datetime.fromtimestamp(self.timestamp).isoformat()
        return result


@dataclass
class AgentTrace:
    """Agent 执行轨迹"""
    trace_id: str
    task: str
    start_time: float
    end_time: Optional[float] = None
    steps: List[ExecutionStep] = None
    final_result: Optional[Dict[str, Any]] = None
    total_tokens: int = 0
    total_api_calls: int = 0
    success: bool = False
    error_message: Optional[str] = None
    
    def __post_init__(self):
        if self.steps is None:
            self.steps = []
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        result = asdict(self)
        result['start_time_str'] = datetime.fromtimestamp(self.start_time).isoformat()
        if self.end_time:
            result['end_time_str'] = datetime.fromtimestamp(self.end_time).isoformat()
            result['total_execution_time'] = self.end_time - self.start_time
        result['steps'] = [step.to_dict() for step in self.steps]
        return result


class AgentObserver:
    """Agent 观测器 - 记录和分析执行过程"""
    
    def __init__(self, log_file: str = "logs/agent_traces.json"):
        self.log_file = log_file
        self.current_trace: Optional[AgentTrace] = None
        self.all_traces: List[AgentTrace] = []
        
        # 确保日志目录存在
        import os
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
    
    def start_trace(self, task: str) -> str:
        """开始新的执行轨迹"""
        trace_id = str(uuid.uuid4())
        self.current_trace = AgentTrace(
            trace_id=trace_id,
            task=task,
            start_time=time.time()
        )
        return trace_id
    
    def log_step(self, 
                 step_type: StepType,
                 input_data: Dict[str, Any],
                 output_data: Dict[str, Any],
                 execution_time: float,
                 token_usage: Optional[Dict[str, int]] = None,
                 error: Optional[str] = None,
                 metadata: Optional[Dict[str, Any]] = None) -> str:
        """记录执行步骤"""
        if not self.current_trace:
            raise RuntimeError("No active trace. Call start_trace() first.")
        
        step_id = str(uuid.uuid4())
        step = ExecutionStep(
            step_id=step_id,
            step_type=step_type,
            timestamp=time.time(),
            input_data=input_data,
            output_data=output_data,
            execution_time=execution_time,
            token_usage=token_usage,
            error=error,
            metadata=metadata
        )
        
        self.current_trace.steps.append(step)
        
        # 更新统计信息
        if token_usage:
            self.current_trace.total_tokens += token_usage.get('total_tokens', 0)
        
        if step_type == StepType.ACTING:
            self.current_trace.total_api_calls += 1
        
        return step_id
    
    def end_trace(self, 
                  final_result: Optional[Dict[str, Any]] = None,
                  success: bool = True,
                  error_message: Optional[str] = None):
        """结束当前执行轨迹"""
        if not self.current_trace:
            raise RuntimeError("No active trace to end.")
        
        self.current_trace.end_time = time.time()
        self.current_trace.final_result = final_result
        self.current_trace.success = success
        self.current_trace.error_message = error_message
        
        # 保存到历史记录
        self.all_traces.append(self.current_trace)
        
        # 保存到文件
        self._save_trace(self.current_trace)
        
        # 清除当前轨迹
        completed_trace = self.current_trace
        self.current_trace = None
        
        return completed_trace
    
    def _save_trace(self, trace: AgentTrace):
        """保存轨迹到文件"""
        try:
            # 读取现有数据
            existing_data = []
            try:
                with open(self.log_file, 'r', encoding='utf-8') as f:
                    existing_data = json.load(f)
            except (FileNotFoundError, json.JSONDecodeError):
                pass
            
            # 添加新轨迹
            existing_data.append(trace.to_dict())
            
            # 保存回文件
            with open(self.log_file, 'w', encoding='utf-8') as f:
                json.dump(existing_data, f, indent=2, ensure_ascii=False)
        
        except Exception as e:
            print(f"Warning: Failed to save trace to file: {e}")
    
    def get_trace_statistics(self, trace: AgentTrace) -> Dict[str, Any]:
        """获取轨迹统计信息"""
        if not trace.end_time:
            return {"error": "Trace not completed"}
        
        total_time = trace.end_time - trace.start_time
        reasoning_steps = [s for s in trace.steps if s.step_type == StepType.REASONING]
        acting_steps = [s for s in trace.steps if s.step_type == StepType.ACTING]
        error_steps = [s for s in trace.steps if s.step_type == StepType.ERROR]
        
        return {
            "trace_id": trace.trace_id,
            "task": trace.task,
            "success": trace.success,
            "total_execution_time": total_time,
            "total_steps": len(trace.steps),
            "reasoning_steps": len(reasoning_steps),
            "acting_steps": len(acting_steps),
            "error_steps": len(error_steps),
            "total_tokens": trace.total_tokens,
            "total_api_calls": trace.total_api_calls,
            "avg_step_time": sum(s.execution_time for s in trace.steps) / len(trace.steps) if trace.steps else 0,
            "tokens_per_step": trace.total_tokens / len(trace.steps) if trace.steps else 0,
            "efficiency_score": self._calculate_efficiency_score(trace)
        }
    
    def _calculate_efficiency_score(self, trace: AgentTrace) -> float:
        """计算效率评分 (0-100)"""
        if not trace.success:
            return 0.0
        
        # 基础分数
        base_score = 100.0
        
        # 根据步骤数量扣分（过多步骤表示效率低）
        step_penalty = max(0, (len(trace.steps) - 5) * 2)  # 超过5步开始扣分
        
        # 根据错误步骤扣分
        error_steps = [s for s in trace.steps if s.step_type == StepType.ERROR]
        error_penalty = len(error_steps) * 10
        
        # 根据执行时间扣分（过长时间表示效率低）
        if trace.end_time:
            time_penalty = max(0, (trace.end_time - trace.start_time - 10) * 2)  # 超过10秒开始扣分
        else:
            time_penalty = 0
        
        final_score = max(0, base_score - step_penalty - error_penalty - time_penalty)
        return round(final_score, 2)
    
    def detect_loops(self, trace: AgentTrace, window_size: int = 3) -> List[Dict[str, Any]]:
        """检测执行循环"""
        loops = []
        
        if len(trace.steps) < window_size * 2:
            return loops
        
        for i in range(len(trace.steps) - window_size * 2 + 1):
            window1 = trace.steps[i:i + window_size]
            window2 = trace.steps[i + window_size:i + window_size * 2]
            
            # 简单的循环检测：比较步骤类型序列
            types1 = [s.step_type for s in window1]
            types2 = [s.step_type for s in window2]
            
            if types1 == types2:
                loops.append({
                    "start_index": i,
                    "pattern_length": window_size,
                    "pattern": [t.value for t in types1],
                    "confidence": 0.8  # 简单实现，固定置信度
                })
        
        return loops
    
    def analyze_decision_quality(self, trace: AgentTrace) -> Dict[str, Any]:
        """分析决策质量"""
        if not trace.steps:
            return {"error": "No steps to analyze"}
        
        reasoning_steps = [s for s in trace.steps if s.step_type == StepType.REASONING]
        acting_steps = [s for s in trace.steps if s.step_type == StepType.ACTING]
        
        # 推理-行动比例
        reasoning_ratio = len(reasoning_steps) / len(trace.steps) if trace.steps else 0
        
        # 工具使用多样性
        tools_used = set()
        for step in acting_steps:
            if 'tool_name' in step.output_data:
                tools_used.add(step.output_data['tool_name'])
        
        # 错误恢复能力
        error_steps = [s for s in trace.steps if s.step_type == StepType.ERROR]
        recovery_attempts = 0
        for i, step in enumerate(trace.steps[:-1]):
            if step.step_type == StepType.ERROR:
                next_step = trace.steps[i + 1]
                if next_step.step_type in [StepType.REASONING, StepType.ACTING]:
                    recovery_attempts += 1
        
        return {
            "reasoning_ratio": round(reasoning_ratio, 3),
            "tools_diversity": len(tools_used),
            "tools_used": list(tools_used),
            "error_count": len(error_steps),
            "recovery_attempts": recovery_attempts,
            "recovery_rate": recovery_attempts / len(error_steps) if error_steps else 1.0,
            "decision_consistency": self._calculate_consistency_score(trace)
        }
    
    def _calculate_consistency_score(self, trace: AgentTrace) -> float:
        """计算决策一致性评分"""
        # 简单实现：基于步骤类型的规律性
        if len(trace.steps) < 3:
            return 1.0
        
        # 计算相邻步骤类型变化的规律性
        transitions = []
        for i in range(len(trace.steps) - 1):
            current_type = trace.steps[i].step_type
            next_type = trace.steps[i + 1].step_type
            transitions.append((current_type, next_type))
        
        # 理想的转换模式：REASONING -> ACTING -> OBSERVING
        ideal_patterns = [
            (StepType.REASONING, StepType.ACTING),
            (StepType.ACTING, StepType.OBSERVING),
            (StepType.OBSERVING, StepType.REASONING)
        ]
        
        consistent_transitions = sum(1 for t in transitions if t in ideal_patterns)
        consistency_score = consistent_transitions / len(transitions) if transitions else 0
        
        return round(consistency_score, 3)
