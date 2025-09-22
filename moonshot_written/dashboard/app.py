"""
Agent 执行轨迹可视化分析工具
基于 Dash 的交互式分析界面
"""
import dash
from dash import dcc, html, Input, Output, callback_context
import plotly.graph_objs as go
import plotly.express as px
import pandas as pd
import json
import os
from datetime import datetime
from typing import Dict, List, Any


class AgentDashboard:
    """Agent 执行轨迹分析仪表板"""
    
    def __init__(self, traces_file: str = "logs/agent_traces.json"):
        self.traces_file = traces_file
        self.app = dash.Dash(__name__)
        self.setup_layout()
        self.setup_callbacks()
    
    def load_traces(self) -> List[Dict]:
        """加载轨迹数据"""
        try:
            if os.path.exists(self.traces_file):
                with open(self.traces_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return []
        except Exception as e:
            print(f"Error loading traces: {e}")
            return []
    
    def setup_layout(self):
        """设置界面布局"""
        self.app.layout = html.Div([
            # 标题
            html.H1("Agent 执行引擎 - 深度分析仪表板", 
                   style={'textAlign': 'center', 'marginBottom': 30}),
            
            # 控制面板
            html.Div([
                html.Div([
                    html.Label("选择轨迹:"),
                    dcc.Dropdown(
                        id='trace-selector',
                        options=[],
                        value=None,
                        placeholder="选择要分析的执行轨迹"
                    )
                ], style={'width': '48%', 'display': 'inline-block'}),
                
                html.Div([
                    html.Button('刷新数据', id='refresh-btn', n_clicks=0,
                               style={'marginTop': 25})
                ], style={'width': '48%', 'float': 'right', 'display': 'inline-block'})
            ], style={'marginBottom': 30}),
            
            # 概览统计
            html.Div(id='overview-stats', style={'marginBottom': 30}),
            
            # 主要图表区域
            html.Div([
                # 执行轨迹时间线
                html.Div([
                    html.H3("执行轨迹时间线"),
                    dcc.Graph(id='timeline-chart')
                ], style={'width': '100%', 'marginBottom': 30}),
                
                # 性能分析
                html.Div([
                    html.Div([
                        html.H3("步骤类型分布"),
                        dcc.Graph(id='step-type-chart')
                    ], style={'width': '48%', 'display': 'inline-block'}),
                    
                    html.Div([
                        html.H3("执行时间分布"),
                        dcc.Graph(id='execution-time-chart')
                    ], style={'width': '48%', 'float': 'right', 'display': 'inline-block'})
                ], style={'marginBottom': 30}),
                
                # 决策分析
                html.Div([
                    html.H3("决策质量分析"),
                    html.Div(id='decision-analysis')
                ], style={'marginBottom': 30}),
                
                # 详细步骤信息
                html.Div([
                    html.H3("执行步骤详情"),
                    html.Div(id='step-details')
                ])
            ])
        ], style={'margin': '20px'})
    
    def setup_callbacks(self):
        """设置回调函数"""
        
        @self.app.callback(
            Output('trace-selector', 'options'),
            Input('refresh-btn', 'n_clicks')
        )
        def update_trace_options(n_clicks):
            """更新轨迹选择选项"""
            traces = self.load_traces()
            options = []
            
            for i, trace in enumerate(traces):
                start_time = datetime.fromtimestamp(trace['start_time']).strftime('%Y-%m-%d %H:%M:%S')
                label = f"{trace['task'][:50]}... ({start_time})"
                if len(trace['task']) <= 50:
                    label = f"{trace['task']} ({start_time})"
                
                options.append({
                    'label': label,
                    'value': i
                })
            
            return options
        
        @self.app.callback(
            [Output('overview-stats', 'children'),
             Output('timeline-chart', 'figure'),
             Output('step-type-chart', 'figure'),
             Output('execution-time-chart', 'figure'),
             Output('decision-analysis', 'children'),
             Output('step-details', 'children')],
            [Input('trace-selector', 'value')]
        )
        def update_analysis(selected_trace_idx):
            """更新分析内容"""
            if selected_trace_idx is None:
                return self.get_empty_outputs()
            
            traces = self.load_traces()
            if selected_trace_idx >= len(traces):
                return self.get_empty_outputs()
            
            trace = traces[selected_trace_idx]
            
            # 概览统计
            overview = self.create_overview_stats(trace)
            
            # 时间线图表
            timeline_fig = self.create_timeline_chart(trace)
            
            # 步骤类型分布图
            step_type_fig = self.create_step_type_chart(trace)
            
            # 执行时间分布图
            exec_time_fig = self.create_execution_time_chart(trace)
            
            # 决策分析
            decision_analysis = self.create_decision_analysis(trace)
            
            # 步骤详情
            step_details = self.create_step_details(trace)
            
            return overview, timeline_fig, step_type_fig, exec_time_fig, decision_analysis, step_details
    
    def get_empty_outputs(self):
        """返回空的输出内容"""
        empty_fig = go.Figure()
        empty_fig.add_annotation(text="请选择一个轨迹进行分析", 
                               xref="paper", yref="paper",
                               x=0.5, y=0.5, showarrow=False)
        
        return (
            html.Div("请选择一个执行轨迹进行分析"),
            empty_fig, empty_fig, empty_fig,
            html.Div("无数据"),
            html.Div("无数据")
        )
    
    def create_overview_stats(self, trace: Dict) -> html.Div:
        """创建概览统计"""
        stats_cards = []
        
        # 基本信息
        basic_info = [
            ("任务", trace['task']),
            ("状态", "成功" if trace['success'] else "失败"),
            ("总步骤数", len(trace['steps'])),
            ("执行时间", f"{trace.get('total_execution_time', 0):.2f}秒"),
            ("Token消耗", trace['total_tokens']),
            ("API调用", trace['total_api_calls'])
        ]
        
        for label, value in basic_info:
            stats_cards.append(
                html.Div([
                    html.H4(str(value), style={'margin': 0, 'color': '#2E86C1'}),
                    html.P(label, style={'margin': 0, 'fontSize': 14})
                ], style={
                    'textAlign': 'center',
                    'padding': '20px',
                    'border': '1px solid #ddd',
                    'borderRadius': '5px',
                    'backgroundColor': '#f9f9f9',
                    'width': '15%',
                    'display': 'inline-block',
                    'margin': '5px'
                })
            )
        
        return html.Div(stats_cards)
    
    def create_timeline_chart(self, trace: Dict) -> go.Figure:
        """创建执行轨迹时间线图"""
        if not trace['steps']:
            return go.Figure()
        
        # 准备数据
        steps = trace['steps']
        start_time = trace['start_time']
        
        x_times = []
        y_steps = []
        colors = []
        texts = []
        
        color_map = {
            'reasoning': '#3498DB',
            'acting': '#E74C3C',
            'observing': '#2ECC71',
            'error': '#E67E22',
            'completion': '#9B59B6'
        }
        
        for i, step in enumerate(steps):
            relative_time = step['timestamp'] - start_time
            x_times.append(relative_time)
            y_steps.append(i)
            colors.append(color_map.get(step['step_type'], '#95A5A6'))
            
            # 创建悬停文本
            hover_text = f"步骤 {i+1}: {step['step_type']}<br>"
            hover_text += f"时间: {relative_time:.2f}s<br>"
            hover_text += f"执行时长: {step['execution_time']:.3f}s"
            if step.get('error'):
                hover_text += f"<br>错误: {step['error'][:50]}..."
            texts.append(hover_text)
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=x_times,
            y=y_steps,
            mode='markers+lines',
            marker=dict(
                size=12,
                color=colors,
                line=dict(width=2, color='white')
            ),
            line=dict(width=2, color='#BDC3C7'),
            text=texts,
            hovertemplate='%{text}<extra></extra>',
            name='执行步骤'
        ))
        
        fig.update_layout(
            title="执行轨迹时间线",
            xaxis_title="相对时间 (秒)",
            yaxis_title="步骤序号",
            hovermode='closest',
            showlegend=False
        )
        
        return fig
    
    def create_step_type_chart(self, trace: Dict) -> go.Figure:
        """创建步骤类型分布图"""
        if not trace['steps']:
            return go.Figure()
        
        # 统计步骤类型
        step_counts = {}
        for step in trace['steps']:
            step_type = step['step_type']
            step_counts[step_type] = step_counts.get(step_type, 0) + 1
        
        labels = list(step_counts.keys())
        values = list(step_counts.values())
        
        colors = ['#3498DB', '#E74C3C', '#2ECC71', '#E67E22', '#9B59B6']
        
        fig = go.Figure(data=[go.Pie(
            labels=labels,
            values=values,
            marker_colors=colors[:len(labels)],
            textinfo='label+percent',
            hovertemplate='%{label}: %{value} 次<br>占比: %{percent}<extra></extra>'
        )])
        
        fig.update_layout(title="步骤类型分布")
        
        return fig
    
    def create_execution_time_chart(self, trace: Dict) -> go.Figure:
        """创建执行时间分布图"""
        if not trace['steps']:
            return go.Figure()
        
        # 准备数据
        step_names = [f"步骤{i+1}" for i in range(len(trace['steps']))]
        exec_times = [step['execution_time'] * 1000 for step in trace['steps']]  # 转换为毫秒
        step_types = [step['step_type'] for step in trace['steps']]
        
        color_map = {
            'reasoning': '#3498DB',
            'acting': '#E74C3C',
            'observing': '#2ECC71',
            'error': '#E67E22',
            'completion': '#9B59B6'
        }
        
        colors = [color_map.get(st, '#95A5A6') for st in step_types]
        
        fig = go.Figure(data=[go.Bar(
            x=step_names,
            y=exec_times,
            marker_color=colors,
            hovertemplate='%{x}<br>执行时间: %{y:.1f}ms<br>类型: %{customdata}<extra></extra>',
            customdata=step_types
        )])
        
        fig.update_layout(
            title="各步骤执行时间",
            xaxis_title="步骤",
            yaxis_title="执行时间 (毫秒)"
        )
        
        return fig
    
    def create_decision_analysis(self, trace: Dict) -> html.Div:
        """创建决策分析内容"""
        if not trace['steps']:
            return html.Div("无步骤数据")
        
        # 分析决策质量
        reasoning_steps = [s for s in trace['steps'] if s['step_type'] == 'reasoning']
        acting_steps = [s for s in trace['steps'] if s['step_type'] == 'acting']
        error_steps = [s for s in trace['steps'] if s['step_type'] == 'error']
        
        reasoning_ratio = len(reasoning_steps) / len(trace['steps'])
        
        # 工具使用分析
        tools_used = set()
        for step in acting_steps:
            if 'tool_name' in step['output_data']:
                tools_used.add(step['output_data']['tool_name'])
        
        analysis_items = [
            html.Div([
                html.H4("推理比例"),
                html.P(f"{reasoning_ratio:.2%}")
            ], className="analysis-item"),
            
            html.Div([
                html.H4("工具多样性"),
                html.P(f"{len(tools_used)} 种工具")
            ], className="analysis-item"),
            
            html.Div([
                html.H4("使用的工具"),
                html.P(", ".join(tools_used) if tools_used else "无")
            ], className="analysis-item"),
            
            html.Div([
                html.H4("错误次数"),
                html.P(f"{len(error_steps)} 次")
            ], className="analysis-item")
        ]
        
        return html.Div(analysis_items, style={
            'display': 'flex',
            'justifyContent': 'space-around',
            'flexWrap': 'wrap'
        })
    
    def create_step_details(self, trace: Dict) -> html.Div:
        """创建步骤详情表格"""
        if not trace['steps']:
            return html.Div("无步骤数据")
        
        details = []
        
        for i, step in enumerate(trace['steps']):
            step_card = html.Div([
                html.H5(f"步骤 {i+1}: {step['step_type'].title()}"),
                html.P(f"时间: {datetime.fromtimestamp(step['timestamp']).strftime('%H:%M:%S.%f')[:-3]}"),
                html.P(f"执行时长: {step['execution_time']*1000:.1f}ms"),
                
                html.Details([
                    html.Summary("输入数据"),
                    html.Pre(json.dumps(step['input_data'], indent=2, ensure_ascii=False))
                ]),
                
                html.Details([
                    html.Summary("输出数据"),
                    html.Pre(json.dumps(step['output_data'], indent=2, ensure_ascii=False))
                ]),
                
                html.Hr() if i < len(trace['steps']) - 1 else None
            ], style={
                'border': '1px solid #ddd',
                'borderRadius': '5px',
                'padding': '15px',
                'margin': '10px 0',
                'backgroundColor': '#f9f9f9'
            })
            
            details.append(step_card)
        
        return html.Div(details)
    
    def run(self, debug: bool = True, port: int = 8050):
        """运行仪表板"""
        print(f"启动 Agent 分析仪表板...")
        print(f"访问地址: http://localhost:{port}")
        self.app.run(debug=debug, port=port)


def main():
    """主函数"""
    dashboard = AgentDashboard()
    dashboard.run()


if __name__ == "__main__":
    main()
