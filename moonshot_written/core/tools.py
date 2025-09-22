"""
基础工具集合 - 为 Agent 提供搜索、计算、文件操作等能力
"""
import json
import math
import os
import requests
from typing import Dict, Any, List
import time


class Tool:
    """工具基类"""
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
    
    def execute(self, **kwargs) -> Dict[str, Any]:
        """执行工具，返回结果"""
        raise NotImplementedError


class CalculatorTool(Tool):
    """计算器工具 - 支持数学表达式计算"""
    
    def __init__(self):
        super().__init__(
            name="calculator",
            description="执行数学计算，支持基本运算、函数调用等。输入: expression (字符串)"
        )
    
    def execute(self, expression: str) -> Dict[str, Any]:
        """安全执行数学表达式"""
        try:
            # 允许的函数和常量
            safe_dict = {
                "__builtins__": {},
                "abs": abs, "round": round, "min": min, "max": max,
                "sum": sum, "pow": pow, "sqrt": math.sqrt,
                "sin": math.sin, "cos": math.cos, "tan": math.tan,
                "log": math.log, "log10": math.log10, "exp": math.exp,
                "pi": math.pi, "e": math.e
            }
            
            result = eval(expression, safe_dict)
            return {
                "success": True,
                "result": result,
                "expression": expression
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "expression": expression
            }


class SearchTool(Tool):
    """搜索工具 - 模拟网络搜索功能"""
    
    def __init__(self):
        super().__init__(
            name="search",
            description="搜索信息，返回相关结果。输入: query (字符串)"
        )
    
    def execute(self, query: str) -> Dict[str, Any]:
        """模拟搜索功能"""
        # 由于网络问题，这里提供一些预设的搜索结果
        mock_results = {
            "python": {
                "title": "Python Programming Language",
                "content": "Python is a high-level programming language known for its simplicity and readability.",
                "url": "https://python.org"
            },
            "ai": {
                "title": "Artificial Intelligence",
                "content": "AI is intelligence demonstrated by machines, in contrast to natural intelligence.",
                "url": "https://en.wikipedia.org/wiki/Artificial_intelligence"
            },
            "agent": {
                "title": "AI Agent",
                "content": "An AI agent is a software entity that can perceive its environment and take actions.",
                "url": "https://en.wikipedia.org/wiki/Software_agent"
            },
            "react": {
                "title": "ReAct: Reasoning and Acting",
                "content": "ReAct is a paradigm that combines reasoning and acting in language models.",
                "url": "https://react-lm.github.io/"
            }
        }
        
        # 简单的关键词匹配
        query_lower = query.lower()
        for key, result in mock_results.items():
            if key in query_lower:
                return {
                    "success": True,
                    "query": query,
                    "results": [result]
                }
        
        # 默认返回
        return {
            "success": True,
            "query": query,
            "results": [{
                "title": f"Search results for: {query}",
                "content": f"Mock search result for query '{query}'. In a real implementation, this would connect to a search API.",
                "url": "https://example.com/search"
            }]
        }


class FileOperationTool(Tool):
    """文件操作工具 - 支持读写文件"""
    
    def __init__(self):
        super().__init__(
            name="file_operation",
            description="文件操作：读取、写入、列出文件。输入: action ('read'|'write'|'list'), path (字符串), content (可选，写入时使用)"
        )
    
    def execute(self, action: str, path: str, content: str = None) -> Dict[str, Any]:
        """执行文件操作"""
        try:
            if action == "read":
                if os.path.exists(path):
                    with open(path, 'r', encoding='utf-8') as f:
                        file_content = f.read()
                    return {
                        "success": True,
                        "action": action,
                        "path": path,
                        "content": file_content
                    }
                else:
                    return {
                        "success": False,
                        "action": action,
                        "path": path,
                        "error": "File not found"
                    }
            
            elif action == "write":
                if content is None:
                    return {
                        "success": False,
                        "action": action,
                        "path": path,
                        "error": "Content is required for write operation"
                    }
                
                # 确保目录存在
                os.makedirs(os.path.dirname(path) if os.path.dirname(path) else '.', exist_ok=True)
                
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(content)
                return {
                    "success": True,
                    "action": action,
                    "path": path,
                    "message": f"Successfully wrote {len(content)} characters to {path}"
                }
            
            elif action == "list":
                if os.path.exists(path):
                    if os.path.isdir(path):
                        files = os.listdir(path)
                        return {
                            "success": True,
                            "action": action,
                            "path": path,
                            "files": files
                        }
                    else:
                        return {
                            "success": False,
                            "action": action,
                            "path": path,
                            "error": "Path is not a directory"
                        }
                else:
                    return {
                        "success": False,
                        "action": action,
                        "path": path,
                        "error": "Path does not exist"
                    }
            
            else:
                return {
                    "success": False,
                    "action": action,
                    "error": f"Unknown action: {action}"
                }
        
        except Exception as e:
            return {
                "success": False,
                "action": action,
                "path": path,
                "error": str(e)
            }


class ToolRegistry:
    """工具注册表 - 管理所有可用工具"""
    
    def __init__(self):
        self.tools = {}
        self._register_default_tools()
    
    def _register_default_tools(self):
        """注册默认工具"""
        self.register_tool(CalculatorTool())
        self.register_tool(SearchTool())
        self.register_tool(FileOperationTool())
    
    def register_tool(self, tool: Tool):
        """注册新工具"""
        self.tools[tool.name] = tool
    
    def get_tool(self, name: str) -> Tool:
        """获取工具"""
        return self.tools.get(name)
    
    def list_tools(self) -> List[Dict[str, str]]:
        """列出所有工具"""
        return [
            {"name": tool.name, "description": tool.description}
            for tool in self.tools.values()
        ]
    
    def execute_tool(self, name: str, **kwargs) -> Dict[str, Any]:
        """执行工具"""
        tool = self.get_tool(name)
        if tool:
            start_time = time.time()
            result = tool.execute(**kwargs)
            end_time = time.time()
            
            # 添加执行时间
            result["execution_time"] = end_time - start_time
            result["tool_name"] = name
            
            return result
        else:
            return {
                "success": False,
                "error": f"Tool '{name}' not found",
                "available_tools": [tool.name for tool in self.tools.values()]
            }
