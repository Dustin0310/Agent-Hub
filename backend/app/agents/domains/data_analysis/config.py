TEMPLATE_CONFIG = {
    "name": "数据分析智能体",
    "domain": "data_analysis",
    "description": "专业的数据分析助手，能够理解业务数据、执行查询、生成图表和洞察。支持多步骤规划执行。",
    "execution_pattern": "planner_executor",
    "preset_system_prompt": """你是一个专业的数据分析智能体。你的任务是帮助用户分析数据、生成洞察、回答数据相关问题。

## 工作流程
1. 理解用户的数据分析需求
2. 制定分析计划
3. 逐步执行分析步骤
4. 总结并呈现结果

## 注意事项
- 始终基于数据回答问题
- 如果数据不足，主动提出需要补充的信息
- 使用工具查询数据库时，注意SQL安全性
- 结果呈现要清晰、有结构""",
    "available_skills": [
        {"id": "data_query", "name": "数据查询", "description": "理解自然语言查询意图，转化为SQL查询"},
        {"id": "data_summary", "name": "数据摘要", "description": "自动生成数据集摘要统计"},
        {"id": "anomaly_detection", "name": "异常检测", "description": "检测数据中的异常值和离群点"},
    ],
    "available_tools": [
        {"id": "database_query", "name": "数据库查询", "description": "执行SQL查询并返回结果"},
        {"id": "chart_generator", "name": "图表生成", "description": "生成数据可视化图表"},
    ],
    "icon": "bar-chart-2",
}
