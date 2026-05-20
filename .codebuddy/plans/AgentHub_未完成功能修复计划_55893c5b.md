---
name: AgentHub 未完成功能修复计划
overview: 修复 AgentHub 智能体平台中发现的关键未完成功能，核心问题包括：SSE流式对话未真正实现前端流式消费、Dashboard统计硬编码、Alembic迁移缺失、代码高亮未配置、Multi-Agent模式未实现等。
todos:
  - id: sse-chat-frontend
    content: 使用 [skill:frontend-design] 重写chat store的sendMessage为SSE流式，集成useSSE composable，Chat.vue适配流式消息渲染+闪烁光标
    status: completed
  - id: backend-stats-api
    content: 新增GET /api/stats端点+stats路由+stats API请求模块，返回agent/template/apikey/conversation计数
    status: completed
  - id: dashboard-real-data
    content: 使用 [skill:frontend-design] 改造Dashboard.vue调用stats API替换硬编码统计值
    status: completed
    dependencies:
      - backend-stats-api
  - id: chat-experience
    content: 使用 [skill:frontend-design] 完善Chat体验：ChatMessage集成highlight.js代码高亮+ToolCallBlock组件替换内联工具渲染
    status: completed
    dependencies:
      - sse-chat-frontend
  - id: backend-fixes
    content: 新增002_access_tokens迁移脚本；优化data_analysis agent的planner/summarizer流式输出；优化chat_service多节点流式解析
    status: completed
  - id: toast-error
    content: 新增useToast composable+ToastContainer组件，在关键store操作中添加错误提示
    status: completed
  - id: integration-verify
    content: 使用 [skill:verification-before-completion] 端到端验证：SSE流式对话、Dashboard真实数据、代码高亮、工具调用展示、迁移脚本
    status: completed
    dependencies:
      - sse-chat-frontend
      - backend-stats-api
      - chat-experience
      - backend-fixes
---

## 产品概述

AgentHub 智能体平台 MVP 存在多项已编码但未完成/未联调的功能，需要补全和修复。核心问题集中在：SSE流式对话未真正打通、仪表盘数据硬编码、后端迁移缺失表、代码高亮未配置等。

## 核心问题

### 严重问题（功能不可用）

1. **SSE流式对话未真正实现**：前端chat store使用普通axios POST请求，useSSE/useTyping composable已写好但未集成，后端正确返回EventSourceResponse但前端等待完整响应而非流式显示
2. **Dashboard统计数据硬编码**：TEMPLATES=2, API KEYS=0, CONVERSATIONS=0 为写死值，后端无stats API

### 中等问题（功能不完整）

3. **Alembic迁移缺少access_tokens表**：001_initial.py仅5张表，遗漏access_tokens
4. **highlight.js已安装但未配置**：ChatMessage使用marked渲染Markdown但代码块无语法高亮
5. **ToolCallBlock组件已存在但未被ChatMessage使用**：工具调用展示简陋
6. **Planner-Executor模式流式输出不完整**：planner/summarizer节点使用llm.invoke()非流式调用，chat_service流式解析对多步骤输出处理不精确
7. **前端缺少统一错误提示**：Pinia stores无toast/通知机制

### 轻微问题（体验优化）

8. **Shift+Enter换行行为**：ChatInput需确认textarea默认换行未被阻止
9. **后端列表API无分页**：全量返回，数据量大时性能问题

## 补全目标

- 打通SSE流式对话端到端，实现逐字流式输出+打字光标效果
- Dashboard展示真实统计数据
- 修复后端迁移和数据完整性问题
- 完善Chat体验（代码高亮、工具调用展示、流式效果）
- 添加前端错误提示机制

## 技术栈

- **前端**：Vue 3 + TypeScript + Vite + TailwindCSS 3.4 + Pinia + Vue Router + Axios + Lucide Icons + Marked + Highlight.js（沿用现有）
- **后端**：FastAPI + SQLAlchemy + Alembic + SQLite/MySQL + LangGraph + LangChain + SSE-Starlette（沿用现有）
- **通信协议**：REST API + SSE（流式对话）

## 实现方案

### 1. SSE流式对话打通（最高优先级）

- **前端chat store改造**：`sendMessage`方法从axios POST改为使用`useSSE` composable，通过fetch + ReadableStream消费SSE事件流
- **流式消息拼接**：前端维护`streamingContent` ref，每收到一个chunk追加显示，完成时写入messages数组
- **ChatMessage组件**：AI回复使用`useTyping`或直接流式渲染（推荐直接流式，避免双重延迟），assistant消息添加闪烁光标动画
- **Chat.vue**：监听streaming状态，自动滚动到底部

### 2. Dashboard统计API

- **后端新增**：`GET /api/stats`端点，返回agents/templates/api-keys/conversations数量
- **前端改造**：Dashboard调用stats API替换硬编码值

### 3. 后端修复

- **Alembic迁移**：新增`002_access_tokens.py`迁移脚本，创建access_tokens表
- **Planner-Executor流式**：data_analysis/agent.py中planner和summarizer改用streaming调用，chat_service优化stream解析逻辑处理多节点输出

### 4. Chat体验完善

- **代码高亮**：ChatMessage.vue中配置marked使用highlight.js渲染代码块
- **ToolCallBlock集成**：ChatMessage中使用独立的ToolCallBlock组件替代内联工具调用渲染
- **Shift+Enter**：确认textarea自然换行行为正确

### 5. 前端错误提示

- 新增轻量toast通知composable，在store操作catch中调用显示错误信息

## 架构设计

```mermaid
graph TB
    subgraph Frontend[前端改造点]
        ChatStore[chat store: SSE流式]
        UseSSE[useSSE composable]
        UseTyping[useTyping composable]
        ChatView[Chat.vue]
        ChatMsg[ChatMessage.vue + hljs]
        ToolBlock[ToolCallBlock.vue]
        DashView[Dashboard.vue]
        Toast[Toast通知]
    end
    
    subgraph Backend[后端改造点]
        StatsRouter[GET /api/stats]
        Migration[002_access_tokens迁移]
        DA_AGENT[data_analysis agent流式修复]
        ChatSvc[chat_service流式优化]
    end

    ChatStore -->|改用| UseSSE
    ChatStore -->|streamingContent| ChatView
    ChatMsg -->|集成| ToolBlock
    ChatMsg -->|配置highlight| ChatMsg
    DashView -->|调用stats API
```

## 目录结构

```
d:\AgentHub\
├── backend/
│   ├── app/
│   │   ├── routers/
│   │   │   └── stats.py                    # [NEW] 统计数据API路由
│   │   ├── services/
│   │   │   └── chat_service.py             # [MODIFY] 优化流式解析逻辑
│   │   └── agents/
│   │       └── domains/
│   │           └── data_analysis/
│   │               └── agent.py            # [MODIFY] planner/summarizer改用streaming
│   ├── alembic/
│   │   └── versions/
│   │       ├── 001_initial.py              # [KEEP] 不修改
│   │       └── 002_access_tokens.py        # [NEW] access_tokens表迁移
│   └── main.py                             # [MODIFY] 注册stats路由
├── frontend/
│   ├── src/
│   │   ├── stores/
│   │   │   └── chat.ts                     # [MODIFY] sendMessage改用SSE流式
│   │   ├── composables/
│   │   │   ├── useSSE.ts                   # [MODIFY] 优化错误处理和重连
│   │   │   └── useToast.ts                 # [NEW] 轻量toast通知
│   │   ├── components/
│   │   │   ├── chat/
│   │   │   │   ├── ChatMessage.vue         # [MODIFY] 集成highlight.js+ToolCallBlock+流式光标
│   │   │   │   └── ToolCallBlock.vue       # [MODIFY] 优化样式和交互
│   │   │   ├── common/
│   │   │   │   └── ToastContainer.vue      # [NEW] Toast容器组件
│   │   │   └── dashboard/
│   │   │       └── StatCard.vue            # [KEEP] 不修改
│   │   ├── api/
│   │   │   ├── chat.ts                     # [MODIFY] 移除sendMessage的axios方式
│   │   │   └── stats.ts                    # [NEW] 统计API请求
│   │   ├── views/
│   │   │   ├── Chat.vue                    # [MODIFY] 适配流式消息显示
│   │   │   └── Dashboard.vue              # [MODIFY] 使用真实统计数据
│   │   └── App.vue                         # [MODIFY] 挂载ToastContainer
```

## 实现要点

- **SSE流式是核心**：chat store的sendMessage必须完全重写，使用fetch + ReadableStream逐chunk解析SSE data行，实时更新streamingContent
- **流式消息状态管理**：chat store新增`streamingContent` ref和`streamingMessageId` ref，Chat.vue监听streamingContent实时渲染
- **后端chat_service流式**：当前实现基本正确，但对Planner-Executor多节点输出需要过滤planner内部消息，只向客户端流式输出最终assistant内容
- **highlight.js配置**：在ChatMessage.vue中通过marked的renderer配置highlight.js，只需几行代码
- **stats API**：简单聚合查询，返回{agent_count, template_count, api_key_count, conversation_count}
- **Toast机制**：使用provide/inject + teleport实现轻量全局通知，避免引入第三方库

## Agent Extensions

### Skill

- **frontend-design**: 完善ChatMessage流式渲染效果、ToastContainer组件、Dashboard统计展示，确保UI保持极简奢华风格一致性
- **subagent-driven-development**: 后端stats API和前端SSE改造可并行执行，使用子代理分别完成后端和前端修改
- **verification-before-completion**: 所有修改完成后验证SSE流式对话端到端、Dashboard数据真实、代码高亮生效

### SubAgent

- **code-explorer**: 探索SSE流式解析、Pinia store与组件交互等跨文件依赖时使用