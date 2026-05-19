---
name: 智能体平台 MVP
overview: 构建一个前后端分离的智能体平台，前端 Vue3 + Element Plus，后端 FastAPI + LangGraph + MySQL。MVP 核心功能包括：Agent模板管理、Agent创建/配置、对话交互、API Key管理。支持分领域编码配置智能体，用户可自定义提示词、知识库、技能、工具等。
design:
  architecture:
    framework: vue
  styleKeywords:
    - Cyberpunk
    - Glassmorphism
    - Dark-mode
    - Gradient
    - Premium
  fontSystem:
    fontFamily: Montserrat
    heading:
      size: 24px
      weight: 700
    subheading:
      size: 16px
      weight: 600
    body:
      size: 14px
      weight: 400
  colorSystem:
    primary:
      - "#6C5CE7"
      - "#A29BFE"
      - "#74B9FF"
    background:
      - "#0F0F1A"
      - "#1A1A2E"
      - "#16213E"
    text:
      - "#EAEAEA"
      - "#B0B0C0"
      - "#FFFFFF"
    functional:
      - "#00D2D3"
      - "#FF6B6B"
      - "#FECA57"
      - "#5F27CD"
todos:
  - id: init-backend
    content: 初始化后端项目骨架：FastAPI + SQLAlchemy + MySQL + Alembic + 目录结构 + 配置 + 数据库连接
    status: pending
  - id: init-frontend
    content: 初始化前端项目骨架：Vue3 + Element Plus + Vite + TypeScript + Pinia + Router + Axios + 目录结构 + 全局样式
    status: pending
  - id: backend-models
    content: 实现全部数据模型（APIKey/Template/Agent/Conversation/Message）+ Alembic迁移 + 预设模板数据
    status: pending
    dependencies:
      - init-backend
  - id: backend-crud
    content: 实现API Key、模板、Agent、会话的CRUD路由和Service
    status: pending
    dependencies:
      - backend-models
  - id: backend-langgraph
    content: 实现LangGraph Agent工厂 + 数据分析智能体 + 工具定义 + SSE对话接口
    status: pending
    dependencies:
      - backend-crud
  - id: frontend-pages
    content: 实现全部页面：布局 + 仪表盘 + APIKey管理 + 模板市场 + 智能体列表/创建 + 对话页
    status: pending
    dependencies:
      - init-frontend
  - id: integration
    content: 前后端联调 + SSE对话端到端测试 + 数据分析智能体验证
    status: pending
    dependencies:
      - backend-langgraph
      - frontend-pages
---

## 产品概述

一个前后端分离的智能体平台，用户可基于领域模板创建和配置智能体，并与智能体进行流式对话交互。平台后端使用LangGraph构建智能体执行引擎，支持提示词拼接、知识库/数据库绑定、技能与工具开关、全局API Key管理等核心能力。

## 核心功能

- **API Key 管理**：全局配置 LLM API Key（支持 OpenAI/Anthropic/自定义），加密存储，创建智能体时绑定任意 Key
- **智能体模板管理**：后端按领域预设模板（如数据分析智能体），模板包含预设系统提示词、可选 Skill 列表、可选 Tool 列表；前端浏览模板详情
- **智能体创建与配置**：用户从模板创建智能体实例，可配置自定义提示词（拼接至系统提示词）、关联知识库/数据库/业务知识库/语义模型、开关 Skill 和 Tool、绑定 API Key
- **对话交互**：SSE 流式对话，支持多轮对话历史、会话管理、工具调用结果展示

## 技术栈

- **前端**：Vue 3 + TypeScript + Vite + Element Plus + Pinia + Vue Router + Axios
- **后端**：FastAPI + SQLAlchemy + Alembic + MySQL + LangGraph + LangChain + SSE-Starlette
- **数据存储**：MySQL（持久化）+ Alembic（数据库迁移）
- **通信协议**：REST API + SSE（流式对话）

## 实现方案

### 系统架构

采用经典前后端分层架构，后端三层分离（Router → Service → Model），LangGraph 作为智能体执行引擎独立于业务层。

```mermaid
graph TB
    subgraph Frontend[前端 Vue3]
        Views[页面组件]
        Stores[Pinia 状态管理]
        API[API 请求层]
    end
    subgraph Backend[后端 FastAPI]
        Routers[API 路由层]
        Services[业务逻辑层]
        Models[数据模型层]
        AgentEngine[LangGraph 引擎]
    end
    subgraph Storage[存储层]
        MySQL[(MySQL)]
    end

    Views --> Stores --> API
    API -->|REST/SSE| Routers
    Routers --> Services
    Services --> Models
    Models --> MySQL
    Services -->|构建Agent| AgentEngine
    AgentEngine -->|工具调用| Services
```

### 数据模型

1. **LLMApiKey**：id, name, provider, api_key(加密), base_url, model_name, is_active, created_at
2. **AgentTemplate**：id, name, domain, description, preset_system_prompt, preset_rag_config(JSON), available_skills(JSON), available_tools(JSON), icon, is_active, created_at
3. **Agent**：id, name, template_id(FK), custom_prompt, knowledge_base_ids(JSON), database_ids(JSON), business_knowledge_ids(JSON), semantic_model_ids(JSON), enabled_skills(JSON), enabled_tools(JSON), api_key_id(FK), config(JSON), is_active, created_at, updated_at
4. **Conversation**：id, agent_id(FK), title, created_at, updated_at
5. **Message**：id, conversation_id(FK), role(user/assistant/tool), content, tool_calls(JSON), metadata(JSON), created_at

### API 设计

- **API Key**：GET/POST /api/api-keys, PUT/DELETE /api/api-keys/{id}
- **Agent Template**：GET /api/agent-templates, GET /api/agent-templates/{id}
- **Agent**：GET/POST /api/agents, GET/PUT/DELETE /api/agents/{id}
- **Conversation**：GET/POST /api/agents/{id}/conversations, DELETE /api/conversations/{id}
- **Chat**：POST /api/conversations/{id}/messages（SSE 流式）, GET /api/conversations/{id}/messages（历史）

### LangGraph Agent 构建逻辑

1. 根据 template_id 获取领域模板，组装系统提示词 = preset_system_prompt + custom_prompt
2. 根据 enabled_skills/enabled_tools 构建可用工具集
3. 根据 api_key_id 获取 LLM 配置
4. 构建 StateGraph：agent 节点（LLM 决策）→ 条件边（判断是否调用工具）→ tool 节点（执行工具）→ 循环
5. 通过 SSE 流式返回响应

### 目录结构

```
d:\DEMO\
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                  # [NEW] FastAPI 入口，CORS配置，路由注册
│   │   ├── config.py                # [NEW] 全局配置管理（数据库URL、密钥等）
│   │   ├── database.py              # [NEW] SQLAlchemy引擎、SessionLocal、Base
│   │   ├── models/                  # [NEW] SQLAlchemy ORM模型
│   │   │   ├── __init__.py
│   │   │   ├── api_key.py           # LLMApiKey模型
│   │   │   ├── agent_template.py    # AgentTemplate模型
│   │   │   ├── agent.py             # Agent模型
│   │   │   ├── conversation.py      # Conversation模型
│   │   │   └── message.py           # Message模型
│   │   ├── schemas/                 # [NEW] Pydantic请求/响应Schema
│   │   │   ├── __init__.py
│   │   │   ├── api_key.py
│   │   │   ├── agent_template.py
│   │   │   ├── agent.py
│   │   │   ├── conversation.py
│   │   │   └── message.py
│   │   ├── routers/                 # [NEW] API路由
│   │   │   ├── __init__.py
│   │   │   ├── api_keys.py          # API Key CRUD
│   │   │   ├── agent_templates.py   # 模板查询
│   │   │   ├── agents.py            # Agent CRUD
│   │   │   ├── conversations.py     # 会话管理
│   │   │   └── chat.py             # SSE流式对话接口
│   │   ├── services/                 # [NEW] 业务逻辑层
│   │   │   ├── __init__.py
│   │   │   ├── api_key_service.py         # API Key增删改查，加密存储
│   │   │   ├── agent_template_service.py    # 模板查询，含预设数据初始化
│   │   ├── agent_service.py           # Agent CRUD + 配置组装
│   │   ├── conversation_service.py  # 会话管理
│   │   └── chat_service.py         # 对话核心：组装Agent → 调用LangGraph → SSE流式
│   │   ├── agents/                  # [NEW] LangGraph智能体定义
│   │   │   ├── __init__.py
│   │   ├── base.py               # Agent工厂：根据模板构建LangGraph StateGraph
│   │   ├── data_analysis.py        # 数据分析智能体实现
│   │   └── registry.py          # Agent模板注册表，启动时加载预设模板数据
│   │       # 查询所有模板
│   │
│   │                    # 用户模板列表
│   └──── template_id)
│   │                # template_name)
│   │                    # domain)
│   │                    # description)
│   │   ├── agents/               # [NEW] LangGraph 智能体执行实例
│   │   │
│   │           agent = self._build_agent(agent_id)
│       # 根据模板构建agent = self
│           config = self._get_config()
│           agent = self._get_agent_instance()
│           available_tools = self._get_tools()
│           system_prompt = self._build_prompt()
│       └── graph = self._build_graph()
│   ├── skills/                # [NEW] Skill定义
│   │   ├── __init__.py
│   └── base.py
│   └── tools/                 # [NEW] Tool定义
│       ├── __init__.py
│       ├── database_query.py      # 数据库查询工具
│       └── base.py
├── alembic/                    # [NEW] 数据库迁移
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
│       └── 001_initial.py  # 初始迁移脚本
├── requirements.txt            # Python依赖
├── .env                       # 环境变量
└── .env.example
├── frontend/
│   ├── src/
│   │   ├── main.ts             # [NEW] 应用入口
│   ├── App.vue                   # [NEW] 根组件
│   ├── router/
│   │   └── index.ts         # 路由配置
│   ├── stores/                # [NEW] Pinia状态管理
│   │   ├── apiKeys.ts           # API Key状态
│   │   ├── agentTemplates.ts    # 模板状态
│   │   ├── agents.ts          # Agent状态
│   │   └── chat.ts         # 对话状态
│   ├── api/                    # [NEW] Axios封装
│   │   ├── index.ts           # 实例+拦截器
│   │   ├── apiKeys.ts
│   ├── agentTemplates.ts
│   │   ├── agents.ts
│   │   └── chat.ts   # 对话API
│   │   ├── views/
│   │   ├── Layout.vue             # [NEW] 页面
│   │   │   Dashboard.vue          # 首页仪表盘
│   │   ├── AgentTemplates.vue     # 模板列表页
│   ├── Agents.vue             # 智能体列表
│   ├── AgentCreate.vue          # [NEW] 创建/编辑智能体
│   ├── Chat.vue               # [NEW] 对话页
│   └── ApiKeys.vue            # API Key管理页
│   ├── components/
│   │   ├── chat/             # [NEW] 对话组件
│   │   │   ├── ChatMessage.vue  # 消息气泡
│   │   │   ├── ChatInput.vue   # 输入框+发送
│   │   │   └── ChatSidebar.vue # 会话侧边栏
│   │   ├── agent/            # [NEW] Agent配置组件
│   │   │   ├── PromptConfig.vue    # 提示词配置
│   │   │   ├── SkillConfig.vue # Skill开关
│   │   │   └── ToolConfig.vue# Tool开关
│   │   └── common/
│   │       └── ...
│   └── styles/
│       └── variables.scss     # [NEW] 全局样式变量
├── package.json
├── vite.config.ts
├── tsconfig.json
└── tsconfig.node.json
```

### 实现要点

- **API Key 加密**：使用 cryptography.Fernet 对 api_key 字段对称加密存储，查询时解密返回脱敏显示
- **SSE 流式对话**：使用 sse-starlette 或自定义 StreamingResponse + asyncio 生成器，后端逐 token 流式输出，前端使用 EventSource 解析SSE事件流
- **LangGraph 构建**：根据 Agent 配置动态构建 StateGraph，通过 template_id 获取模板，组装 system_prompt，绑定 tools，创建 CompiledGraph
- **模板预设**：启动时自动向数据库注册预设模板（数据分析智能体等），通过 registry 模式管理
- **前端对话界面**：支持 Markdown 渲染 tool_calls 展示（代码块、表格等），流式打字效果，工具调用结果高亮

## 设计风格

采用深色科技风设计语言，打造专业AI平台视觉体验。深色背景搭配蓝紫渐变强调色，营造智能、未来感氛围。卡片使用毛玻璃效果，配合微妙光晕与渐变边框，整体界面层次分明且高级。

## 页面规划

### 1. 主布局 Layout

- **顶栏**：Logo + 平台名称「AgentHub」+ 全局搜索 + API Key 设置入口，深色毛玻璃背景
- **侧边栏**：导航菜单（仪表盘、模板市场、我的智能体、对话），深色半透明，当前项蓝紫渐变高亮
- **内容区**：右侧主内容区域，深色底色

### 2. 仪表盘 Dashboard

- **统计卡片区**：4张毛玻璃卡片（智能体数量、对话数、API Key数、模板数），大号数字+图标+渐变底色
- **最近智能体**：最近使用的智能体列表卡片，快速进入对话
- **快速操作**：创建智能体、管理API Key入口按钮

### 3. 模板市场 AgentTemplates

- **模板网格**：卡片式展示所有领域模板，每张含图标、名称、领域标签、描述、可用Skill/Tool数量
- **模板详情弹窗**：点击查看完整预设配置信息、预设提示词摘要

### 4. 我的智能体 Agents

- **智能体列表**：表格或卡片列表，显示名称、模板、绑定API Key、状态、操作
- **创建/编辑弹窗或页面**：多步骤表单
- Step1 基本信息（名称、选择模板、绑定API Key）
- Step2 提示词配置（预设提示词只读 + 自定义提示词输入）
- Step3 能力配置（Skill开关、Tool开关，从模板可选列表勾选）
- Step4 关联资源（知识库、数据库、业务知识库、语义模型，MVP先做UI预留）

### 5. 对话 Chat

- **左栏**：当前智能体信息 + 会话列表，新建对话按钮
- **中栏**：消息流，用户消息右对齐蓝紫渐变气泡，AI消息左对齐深色卡片，支持Markdown渲染，Tool调用可折叠展示
- **底栏**：输入框 + 发送，Shift+Enter换行，Enter发送，流式打字效果
- **右栏**（可选）：智能体配置摘要

### 6. API Key 管理 ApiKeys

- **列表**：表格展示名称、Provider、模型、状态
- **新增/编辑**：弹窗表单，Key输入密码框脱敏显示
- **删除确认**

## Agent Extensions

### Skill

- **brainstorming**: 在开始编码前使用，明确需求细节和设计方向，确保实现方案完整
- **frontend-design**: 构建前端页面时使用，生成高质量、专业的UI代码，确保设计效果达到高标准
- **writing-plans**: 编写多步骤实现计划时使用，确保任务分解合理、执行有序
- **dispatching-parallel-agents**: 前后端独立任务并行开发时使用，提升效率
- **subagent-driven-development**: 执行实现计划时使用，独立子代理并行完成各模块

### SubAgent

- **code-explorer**: 需要跨文件搜索或大范围代码探索时使用