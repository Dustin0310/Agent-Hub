# Agent Hub - 智能体平台

一个前后端分离的智能体平台，支持分领域配置智能体、流式对话、多执行模式。

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3 + TypeScript + TailwindCSS + Pinia + Vue Router |
| 后端 | FastAPI + SQLAlchemy + LangGraph + LangChain |
| 数据库 | SQLite（开发）/ MySQL（生产） |
| 对话 | SSE 流式输出 |

## 快速启动

### 后端

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8002 --reload
```

### 前端

```bash
cd frontend
npm install
npm run dev
```

访问 http://localhost:5173

## 核心功能

### 1. API Key 管理
- 全局配置 LLM API Key（OpenAI / Anthropic / 自定义）
- 加密存储，脱敏显示
- 创建智能体时绑定任意 Key

### 2. 智能体模板
- 后端按领域预设模板（数据分析 / 通用对话）
- 模板包含预设系统提示词、可选 Skill、可选 Tool
- 三种执行模式：ReAct / Planner-Executor / Multi-Agent

### 3. 智能体创建与配置
- 从模板创建，4 步向导
- 自定义提示词（拼接至系统提示词）
- Skills / Tools 开关配置
- API Key 绑定

### 4. 对话交互
- SSE 流式输出
- 多轮对话历史
- 工具调用可视化
- 会话管理

## 添加新领域智能体

1. 在 `backend/app/agents/domains/` 下新建目录
2. 实现 `config.py`（TEMPLATE_CONFIG）和 `agent.py`（可选，自定义 LangGraph 图）
3. 在 `skills/` 和 `tools/` 下定义领域专属能力
4. 启动时自动注册到模板列表

## 项目结构

```
backend/
├── app/
│   ├── main.py          # FastAPI 入口
│   ├── config.py         # 配置管理
│   ├── database.py       # 数据库连接
│   ├── models/           # SQLAlchemy 模型
│   ├── schemas/          # Pydantic Schema
│   ├── routers/          # API 路由
│   ├── services/         # 业务逻辑
│   └── agents/           # LangGraph 智能体
│       ├── base.py       # Agent 工厂（三种执行模式模板）
│       ├── registry.py   # 模板注册表
│       ├── domains/      # 各领域 Agent
│       │   └── data_analysis/
│       └── shared/       # 跨领域共享工具
frontend/
├── src/
│   ├── views/            # 页面组件
│   ├── components/       # UI 组件
│   ├── stores/           # Pinia 状态管理
│   ├── api/              # API 请求层
│   ├── composables/      # 组合式函数
│   └── router/           # 路由配置
```
