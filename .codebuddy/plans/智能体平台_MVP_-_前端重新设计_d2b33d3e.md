---
name: 智能体平台 MVP - 前端重新设计
overview: 基于用户选择的极简奢华风 + 沉浸式全屏布局 + 类ChatGPT对话风格，重新设计智能体平台前端方案。前端使用 Vue3 + TailwindCSS（替代Element Plus），后端不变（FastAPI + LangGraph + MySQL）。
design:
  architecture:
    framework: vue
  styleKeywords:
    - Minimalist Luxury
    - Dark-mode
    - Gold Accent
    - Immersive
    - Refined Typography
    - Subtle Motion
  fontSystem:
    fontFamily: Playfair-Display,DM-Sans,JetBrains-Mono
    heading:
      size: 48px
      weight: 300
    subheading:
      size: 18px
      weight: 500
    body:
      size: 14px
      weight: 400
  colorSystem:
    primary:
      - "#C9A96E"
      - "#D4BA8A"
      - "#8B7A4E"
    background:
      - "#0A0A0F"
      - "#12121A"
      - "#1A1A25"
      - "#22222E"
    text:
      - "#F5F5F7"
      - "#8E8E93"
      - "#48484A"
    functional:
      - "#34C759"
      - "#FF453A"
      - "#FFD60A"
      - "#64D2FF"
todos:
  - id: init-backend
    content: 初始化后端项目骨架：FastAPI + SQLAlchemy + MySQL + Alembic + 目录结构 + 配置 + 数据库连接
    status: completed
  - id: init-frontend
    content: 使用 [skill:frontend-design] 初始化前端项目：Vue3 + Vite + TailwindCSS + Pinia + Router + 沉浸式布局 + 极简奢华设计系统(字体/CSS变量/全局样式)
    status: completed
  - id: backend-models
    content: 实现全部数据模型(APIKey/Template/Agent/Conversation/Message) + Alembic迁移 + 预设模板数据
    status: completed
    dependencies:
      - init-backend
  - id: backend-crud
    content: 实现API Key、模板、Agent、会话的CRUD路由和Service
    status: completed
    dependencies:
      - backend-models
  - id: backend-langgraph
    content: 实现LangGraph Agent工厂 + 数据分析智能体 + 工具定义 + SSE对话接口
    status: completed
    dependencies:
      - backend-crud
  - id: frontend-pages
    content: 使用 [skill:frontend-design] 实现全部页面：沉浸式布局 + 仪表盘 + 模板市场 + 智能体列表/创建 + 对话页 + API Key管理
    status: completed
    dependencies:
      - init-frontend
  - id: integration
    content: 前后端联调 + SSE对话端到端测试 + 数据分析智能体验证
    status: completed
    dependencies:
      - backend-langgraph
      - frontend-pages
---

## 产品概述

一个前后端分离的智能体平台，用户可基于领域模板创建和配置智能体，并与智能体进行流式对话交互。平台后端使用 LangGraph 构建智能体执行引擎，支持提示词拼接、知识库/数据库绑定、技能与工具开关、全局 API Key 管理等核心能力。

## 核心功能

- **API Key 管理**：全局配置 LLM API Key（支持 OpenAI/Anthropic/自定义），加密存储，创建智能体时绑定任意 Key
- **智能体模板管理**：后端按领域预设模板（如数据分析智能体），模板包含预设系统提示词、可选 Skill 列表、可选 Tool 列表；前端浏览模板详情
- **智能体创建与配置**：用户从模板创建智能体实例，可配置自定义提示词（拼接至系统提示词）、关联知识库/数据库/业务知识库/语义模型、开关 Skill 和 Tool、绑定 API Key
- **对话交互**：SSE 流式对话，支持多轮对话历史、会话管理、工具调用结果展示

## 技术栈

- **前端**：Vue 3 + TypeScript + Vite + TailwindCSS 3.4.17 + Pinia + Vue Router + Axios + Lucide Icons + Marked + Highlight.js
- **后端**：FastAPI + SQLAlchemy + Alembic + MySQL + LangGraph + LangChain + SSE-Starlette
- **数据存储**：MySQL（持久化）+ Alembic（数据库迁移）
- **通信协议**：REST API + SSE（流式对话）

## 系统架构

采用经典前后端分层架构，后端三层分离（Router -> Service -> Model），LangGraph 作为智能体执行引擎独立于业务层。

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

## 数据模型

1. **LLMApiKey**：id, name, provider, api_key(加密), base_url, model_name, is_active, created_at
2. **AgentTemplate**：id, name, domain, description, execution_pattern(react/planner_executor/multi_agent), preset_system_prompt, preset_rag_config(JSON), available_skills(JSON), available_tools(JSON), icon, is_active, created_at
3. **Agent**：id, name, template_id(FK), custom_prompt, knowledge_base_ids(JSON), database_ids(JSON), business_knowledge_ids(JSON), semantic_model_ids(JSON), enabled_skills(JSON), enabled_tools(JSON), api_key_id(FK), config(JSON), is_active, created_at, updated_at
4. **Conversation**：id, agent_id(FK), title, created_at, updated_at
5. **Message**：id, conversation_id(FK), role(user/assistant/tool), content, tool_calls(JSON), metadata(JSON), created_at

## API 设计

- **API Key**：GET/POST /api/api-keys, PUT/DELETE /api/api-keys/{id}
- **Agent Template**：GET /api/agent-templates, GET /api/agent-templates/{id}
- **Agent**：GET/POST /api/agents, GET/PUT/DELETE /api/agents/{id}
- **Conversation**：GET/POST /api/agents/{id}/conversations, DELETE /api/conversations/{id}
- **Chat**：POST /api/conversations/{id}/messages (SSE 流式), GET /api/conversations/{id}/messages (历史)

## 目录结构

```
d:\DEMO\
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                    # [NEW] FastAPI入口, CORS配置, 路由注册
│   │   ├── config.py                  # [NEW] 全局配置管理
│   │   ├── database.py                # [NEW] SQLAlchemy引擎, SessionLocal, Base
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── api_key.py             # [NEW] LLMApiKey模型
│   │   │   ├── agent_template.py      # [NEW] AgentTemplate模型
│   │   │   ├── agent.py               # [NEW] Agent模型
│   │   │   ├── conversation.py        # [NEW] Conversation模型
│   │   │   └── message.py             # [NEW] Message模型
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── api_key.py             # [NEW] API Key请求/响应Schema
│   │   │   ├── agent_template.py      # [NEW] 模板Schema
│   │   │   ├── agent.py               # [NEW] Agent Schema
│   │   │   ├── conversation.py        # [NEW] 会话Schema
│   │   │   └── message.py             # [NEW] 消息Schema
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   ├── api_keys.py            # [NEW] API Key CRUD路由
│   │   │   ├── agent_templates.py     # [NEW] 模板查询路由
│   │   │   ├── agents.py              # [NEW] Agent CRUD路由
│   │   │   ├── conversations.py       # [NEW] 会话管理路由
│   │   │   └── chat.py               # [NEW] SSE流式对话路由
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── api_key_service.py     # [NEW] API Key增删改查+加密
│   │   │   ├── agent_template_service.py  # [NEW] 模板查询+预设数据初始化
│   │   │   ├── agent_service.py       # [NEW] Agent CRUD+配置组装
│   │   │   ├── conversation_service.py # [NEW] 会话管理
│   │   │   └── chat_service.py        # [NEW] 对话核心: 组装Agent->LangGraph->SSE
│   │   ├── agents/                        # 领域智能体模块(每个agent自包含目录)
│   │   │   ├── __init__.py                # [NEW] 自动发现并注册所有agent模块
│   │   │   ├── base.py                    # [NEW] Agent基类+工厂: 三种StateGraph模板(ReAct/Planner-Executor/Multi-Agent)
│   │   │   ├── registry.py               # [NEW] Agent注册表, 自动扫描domains/注册模板
│   │   │   ├── domains/                   # [NEW] 各领域Agent实现(每个目录=一个领域)
│   │   │   │   ├── __init__.py
│   │   │   │   ├── data_analysis/         # [NEW] 数据分析智能体 (Planner-Executor模式)
│   │   │   │   │   ├── __init__.py        # 导出 DataAnalysisAgent
│   │   │   │   │   ├── agent.py           # LangGraph StateGraph: planner→execute_step→replan循环
│   │   │   │   │   ├── config.py          # execution_pattern="planner_executor", 预设提示词/skill/tool
│   │   │   │   │   ├── prompts.py         # 领域专属prompt模板(planner_prompt/step_prompt/replan_prompt)
│   │   │   │   │   ├── skills/            # 领域专属Skills
│   │   │   │   │   │   ├── __init__.py
│   │   │   │   │   │   └── data_query.py  # 数据查询技能
│   │   │   │   │   └── tools/             # 领域专属Tools
│   │   │   │   │       ├── __init__.py
│   │   │   │   │       ├── database_query.py  # 数据库查询工具
│   │   │   │   │       └── chart_generator.py  # 图表生成工具
│   │   │   │   ├── code_review/           # [FUTURE] 代码审查智能体 (Multi-Agent协作模式)
│   │   │   │   │   ├── __init__.py
│   │   │   │   │   ├── agent.py           # supervisor→[lint_agent,security_agent,style_agent]
│   │   │   │   │   ├── config.py          # execution_pattern="multi_agent"
│   │   │   │   │   ├── sub_agents/        # 子Agent定义
│   │   │   │   │   │   ├── linter.py
│   │   │   │   │   │   ├── security.py
│   │   │   │   │   │   └── stylist.py
│   │   │   │   │   ├── skills/
│   │   │   │   │   └── tools/
│   │   │   │   └── content_writing/       # [FUTURE] 内容创作智能体 (ReAct模式)
│   │   │   │       ├── __init__.py
│   │   │   │       ├── agent.py           # 标准react循环
│   │   │   │       ├── config.py          # execution_pattern="react"
│   │   │   │       ├── skills/
│   │   │   │       └── tools/
│   │   │   └── shared/                    # [NEW] 跨领域共享的Skills和Tools
│   │   │       ├── __init__.py
│   │   │       ├── skills/
│   │   │       │   ├── __init__.py
│   │   │       │   └── brainstorming.py   # 头脑风暴技能(通用)
│   │   │       └── tools/
│   │   │           ├── __init__.py
│   │   │           └── web_search.py      # 网页搜索工具(通用)
│   ├── alembic/
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/
│   │       └── 001_initial.py        # [NEW] 初始迁移脚本
│   ├── requirements.txt
│   ├── .env
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── main.ts                   # [NEW] 应用入口
│   │   ├── App.vue                   # [NEW] 根组件
│   │   ├── index.css                 # [NEW] TailwindCSS + CSS变量 + 字体导入 + 全局样式
│   │   ├── router/
│   │   │   └── index.ts             # [NEW] 路由配置
│   │   ├── stores/
│   │   │   ├── apiKeys.ts            # [NEW] API Key状态
│   │   │   ├── agentTemplates.ts     # [NEW] 模板状态
│   │   │   ├── agents.ts            # [NEW] Agent状态
│   │   │   └── chat.ts              # [NEW] 对话状态(SSE流)
│   │   ├── api/
│   │   │   ├── index.ts             # [NEW] Axios实例+拦截器
│   │   │   ├── apiKeys.ts           # [NEW] API Key请求
│   │   │   ├── agentTemplates.ts    # [NEW] 模板请求
│   │   │   ├── agents.ts            # [NEW] Agent请求
│   │   │   └── chat.ts             # [NEW] 对话请求(SSE)
│   │   ├── views/
│   │   │   ├── ImmersiveLayout.vue  # [NEW] 沉浸式主布局(左边缘悬浮导航)
│   │   │   ├── Dashboard.vue        # [NEW] 仪表盘: 统计卡片+最近智能体
│   │   │   ├── Templates.vue        # [NEW] 模板市场: 网格+滑入详情
│   │   │   ├── Agents.vue           # [NEW] 智能体列表
│   │   │   ├── AgentCreate.vue      # [NEW] 创建/编辑智能体(多步骤)
│   │   │   ├── Chat.vue             # [NEW] 对话页(三栏沉浸式)
│   │   │   └── ApiKeys.vue          # [NEW] API Key管理
│   │   ├── components/
│   │   │   ├── layout/
│   │   │   │   ├── FloatingNav.vue   # [NEW] 左边缘悬浮导航栏(hover展开)
│   │   │   │   └── BrandMark.vue     # [NEW] 右上角品牌标识
│   │   │   ├── dashboard/
│   │   │   │   ├── StatCard.vue      # [NEW] 统计卡片(accent左边框)
│   │   │   │   └── RecentAgentCard.vue # [NEW] 最近智能体卡片
│   │   │   ├── template/
│   │   │   │   ├── TemplateCard.vue   # [NEW] 模板卡片
│   │   │   │   └── TemplateDetail.vue # [NEW] 滑入详情面板
│   │   │   ├── agent/
│   │   │   │   ├── AgentRow.vue       # [NEW] 智能体列表行
│   │   │   │   ├── StepIndicator.vue  # [NEW] 步骤指示器
│   │   │   │   ├── PromptEditor.vue   # [NEW] 提示词编辑器(预设+自定义)
│   │   │   │   ├── SkillToggle.vue    # [NEW] Skill开关
│   │   │   │   └── ToolToggle.vue     # [NEW] Tool开关
│   │   │   ├── chat/
│   │   │   │   ├── ChatSidebar.vue    # [NEW] 左侧会话列表
│   │   │   │   ├── ChatMessage.vue    # [NEW] 消息(用户气泡/AI文字/工具折叠)
│   │   │   │   ├── ChatInput.vue      # [NEW] 底部输入区(金色发送按钮)
│   │   │   │   ├── ToolCallBlock.vue  # [NEW] 工具调用折叠块
│   │   │   │   └── AgentSummary.vue   # [NEW] 右侧配置摘要面板
│   │   │   └── common/
│   │   │       ├── GoldButton.vue     # [NEW] 金色描边按钮
│   │   │       ├── SlideOver.vue      # [NEW] 右侧滑入面板
│   │   │       └── Modal.vue          # [NEW] 居中模态框
│   │   └── composables/
│   │       ├── useSSE.ts              # [NEW] SSE流式请求封装
│   │       └── useTyping.ts           # [NEW] 流式打字效果
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── tsconfig.app.json
│   ├── tsconfig.node.json
│   ├── tailwind.config.ts
│   └── postcss.config.js
```

## 实现要点

- **API Key 加密**：使用 cryptography.Fernet 对称加密存储，查询时解密返回脱敏显示
- **SSE 流式对话**：后端 sse-starlette 逐 token 输出，前端 EventSource 解析 + useSSE composable
- **Agent执行模式(混合)**：支持三种LangGraph执行模式，各领域Agent在config.py中声明使用哪种模式：
  - **ReAct模式**：agent节点(LLM推理) → 条件边(是否调用tool) → tool节点(执行) → 循环。适用于简单对话/单步决策场景
  - **Planner-Executor模式**：planner节点(LLM制定多步计划) → 逐步执行plan步骤 → replan节点(根据结果决定是否调整) → 继续或结束。适用于复杂数据分析/多步骤任务
  - **Multi-Agent协作模式**：supervisor节点(路由决策) → 子Agent节点(各司其职的专门Agent) → 回到supervisor汇总。适用于需要多种角色协作的复杂场景
  - base.py提供三种模式的StateGraph模板，领域Agent通过config.execution_pattern选择，也可在agent.py中完全自定义Graph
- **Agent模块化扩展**：每个领域Agent自包含在 `agents/domains/{domain_name}/` 目录下，含agent.py(图定义)、config.py(模板配置)、skills/、tools/。添加新Agent只需: ①新建目录 ②实现agent.py和config.py ③registry自动发现注册
- **模板预设**：启动时registry自动扫描domains/目录，读取各agent的config.py注册模板到数据库
- **TailwindCSS 定制**：通过 tailwind.config.ts 扩展色彩/字体/动画，index.css 定义CSS变量
- **沉浸式布局**：左边缘悬浮导航(hover展开)，无传统顶栏，内容全屏
- **字体加载**：Google Fonts 导入 Playfair Display + DM Sans + JetBrains Mono
- **流式打字**：useTyping composable 控制逐字出现 + 闪烁光标
- **Markdown渲染**：marked + highlight.js 渲染AI回复中的代码块和格式

## 设计风格：极简奢华

克制而精致。深色背景如天鹅绒般柔和，排版如高级杂志般讲究，动效如呼吸般自然。没有多余装饰，只有品质本身。沉浸式全屏布局，左边缘悬浮导航(hover展开)，内容优先。对话页三栏布局，类ChatGPT简洁气泡+流式输出+侧栏会话列表。

### 页面规划

**1. 沉浸式主布局 ImmersiveLayout**

- 左边缘悬浮导航：6图标竖排，贴左边缘，半透明，hover展开文字标签(48px->160px)
- 右上角品牌标识"AGENT HUB"(Playfair Display, 极细字重)
- 内容区占满剩余空间

**2. 仪表盘 Dashboard**

- 大标题"Overview"(Playfair Display, 48px, weight:300)
- 4张统计卡片横排(overline标签+大数字+左边框accent金色)
- "Recent Agents"横排卡片，点击进入对话
- 右下角悬浮"+ Create Agent"金色描边按钮

**3. 模板市场 Templates**

- 标题"Templates"+overline"BROWSE AGENT PATTERNS"
- 3列自适应网格卡片(领域标签+名称+描述+skill/tool计数)
- hover: accent边框+微升
- 点击: 右侧滑入400px详情面板(SlideOver)

**4. 我的智能体 Agents**

- 列表视图，每行: 名称+模板标签+API Key名+状态点+操作图标
- 极细分隔线，hover行背景微亮
- 右侧"New Agent"金色描边按钮

**5. 创建智能体 AgentCreate**

- 左侧竖向步骤指示器(1/2/3/4)，当前金色已完成打勾
- Step1基础信息/Step2提示词(预设只读+自定义编辑)/Step3能力配置(skills/tools开关)/Step4关联资源(Coming Soon)

**6. 对话页 Chat(三栏)**

- 左栏260px: 智能体信息+New Chat+会话列表+设置入口
- 中栏flex-1: 用户消息右对齐气泡/AI消息左对齐纯文字+accent圆点/Tool调用可折叠/流式打字
- 底部输入: 圆角输入框+圆形金色发送按钮
- 右栏280px(默认收起): 配置摘要

**7. API Key管理**

- 简洁列表: 名称+Provider标签+Model+状态+操作
- 新增弹窗: 居中模态框, Key密码模式+眼睛切换

## Skills

- **frontend-design**: 构建前端页面时使用，生成高品质极简奢华风UI代码，确保视觉达到premium标准
- **writing-plans**: 编写多步骤实现计划时使用，确保任务分解合理
- **subagent-driven-development**: 执行实现计划时使用，独立子代理并行完成各模块
- **dispatching-parallel-agents**: 前后端独立任务并行开发时使用

## SubAgent

- **code-explorer**: 需要跨文件搜索或大范围代码探索时使用