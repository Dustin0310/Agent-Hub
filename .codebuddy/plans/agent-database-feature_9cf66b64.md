---
name: agent-database-feature
overview: 实现Agent配置中的Database功能：后端新增Database模型（存储数据库连接信息）+ CRUD + 连接测试 + 真实SQL查询工具；前端新增Database管理页面 + AgentCreate中选择数据库资源
design:
  architecture:
    framework: vue
  styleKeywords:
    - Glassmorphism
    - Dark theme
    - Tech premium
  fontSystem:
    fontFamily: PingFang-SC
    heading:
      size: 32px
      weight: 600
    subheading:
      size: 18px
      weight: 500
    body:
      size: 16px
      weight: 400
  colorSystem:
    primary:
      - "#D4A853"
      - "#C9963A"
      - "#B8862D"
    background:
      - "#0D1117"
      - "#161B22"
      - "#21262D"
    text:
      - "#E6EDF3"
      - "#8B949E"
      - "#6E7681"
    functional:
      - "#3FB950"
      - "#F85149"
      - "#D29922"
todos:
  - id: backend-model-schema
    content: 创建 DatabaseConfig 模型、Schema、迁移脚本 005
    status: completed
  - id: backend-service-router
    content: 实现 database_config_service (CRUD+test_connection+get_connections_by_ids) 和 databases router (CRUD+test)
    status: completed
    dependencies:
      - backend-model-schema
  - id: backend-dynamic-tool
    content: 改造 database_query 为动态工具工厂，修改 base.py/chat_service/data_analysis agent 传入数据库连接
    status: completed
    dependencies:
      - backend-service-router
  - id: frontend-databases-page
    content: 创建 databases API 类型、Pinia store、Databases.vue 管理页面、路由和导航入口
    status: completed
  - id: frontend-agent-database
    content: AgentCreate.vue Step 4 中 Database 从 Coming Soon 改为可选列表，form 增加 database_ids
    status: completed
    dependencies:
      - frontend-databases-page
  - id: integration-verify
    content: 端到端验证：创建数据库连接、测试连通性、Agent关联数据库、对话中执行真实SQL查询
    status: completed
    dependencies:
      - backend-dynamic-tool
      - frontend-agent-database
---

## 产品概述

在 Agent 配置中实现 Database 功能，让用户可以配置外部数据库连接，并在 Agent 对话中通过 `database_query` 工具查询真实数据。

## 核心功能

1. **数据库连接管理**：CRUD 管理外部数据库连接（MySQL/PostgreSQL/SQLite），支持名称、类型、主机、端口、数据库名、用户名、加密密码等配置
2. **连接测试**：创建/编辑数据库连接时可测试连通性
3. **Agent 关联数据库**：Agent 创建/编辑的 Step 4 中，将 Database 从 "Coming Soon" 改为可选列表，勾选后关联到 agent.database_ids
4. **真实查询执行**：`database_query` 工具从模拟数据改为真实执行 SQL 查询，根据 Agent 关联的数据库连接动态注入连接信息
5. **前端导航新增**：侧边栏新增 Database 入口，进入数据库连接管理页面

## 视觉效果

- 数据库管理页面风格与 KnowledgeBases 页面一致（卡片列表 + 创建/编辑弹窗 + 详情面板）
- Agent 配置中数据库选择与知识库选择交互一致（勾选卡片）
- 连接测试按钮带状态反馈（成功/失败 toast）

## 技术栈

- 后端：FastAPI + SQLAlchemy + Alembic + pymysql/psycopg2（复用现有栈）
- 前端：Vue 3 + TypeScript + Pinia（复用现有栈）
- 加密：复用已有 Fernet 加密（`api_key_service.encrypt_key/decrypt_key`）

## 实现方案

### 核心设计：DatabaseConfig 模型 + 动态工具工厂

新建 `DatabaseConfig` 模型存储外部数据库连接信息，密码使用已有 Fernet 加密。修改 `database_query` 工具为动态工具工厂模式：在构建 Agent Graph 时，根据 `agent.database_ids` 从数据库查询连接配置，为每个关联数据库生成对应的 `database_query_{name}` 工具，LLM 可选择查询不同数据库。

### 数据库变更

**迁移 005**：新建 `database_configs` 表

- id, name, description, db_type(mysql/postgresql/sqlite), host, port, database_name, username, encrypted_password, is_active, created_at, updated_at

### 后端变更

1. **models/database_config.py** [NEW]：DatabaseConfig 模型
2. **schemas/database_config.py** [NEW]：Create/Update/Response/TestResult schemas
3. **services/database_config_service.py** [NEW]：CRUD + `test_connection()` + `get_connections_by_ids()`
4. **routers/databases.py** [NEW]：REST endpoints（CRUD + POST /{id}/test）
5. **agents/domains/data_analysis/tools/database_query.py** [MODIFY]：改为动态工具工厂 `create_database_tools(db_configs)` -> 生成带真实连接的 LangChain tool 列表
6. **agents/base.py** [MODIFY]：`build_agent_graph` 增加 `database_ids` 参数，查询连接配置后传入工具工厂
7. **agents/domains/data_analysis/agent.py** [MODIFY]：`create_data_analysis_graph` 增加 `db_configs` 参数
8. **services/chat_service.py** [MODIFY]：查询 agent 的 database_ids 对应连接，传入 graph builder
9. **main.py** [MODIFY]：注册 databases router

### 前端变更

1. **api/databases.ts** [NEW]：DatabaseConfig 类型 + API 调用
2. **stores/databases.ts** [NEW]：Pinia store
3. **views/Databases.vue** [NEW]：数据库连接管理页面
4. **router/index.ts** [MODIFY]：新增 /databases 路由
5. **components/layout/FloatingNav.vue** [MODIFY]：新增 Database 导航项
6. **views/AgentCreate.vue** [MODIFY]：Step 4 中 Database 从 Coming Soon 改为可选列表

### 关键技术决策

1. **密码加密**：复用 `api_key_service.encrypt_key/decrypt_key`，不引入新的加密机制
2. **动态工具工厂**：为每个关联数据库生成独立的 LangChain `@tool`，工具名包含数据库名避免冲突，LLM 能区分不同数据源
3. **SQL 安全**：database_query 工具限制只允许 SELECT 语句，设置结果集上限（100行），超时控制（10s）
4. **连接池**：每次查询创建新连接并关闭，避免长连接泄漏（Agent 场景下查询频率低）

## 实现注意事项

- MySQL 用 pymysql（已在 requirements.txt），PostgreSQL 需新增 psycopg2-binary 依赖
- SQLite 类型只需 file_path 字段，host/port/database_name/username/password 可为空
- 动态工具的 tool name 不能含特殊字符，需将数据库名 sanitize 为合法标识符
- chat_service 中查询 database_configs 需在同一个 db session 中完成
- 连接测试需设置短超时（5s），避免长时间等待

## 目录结构

```
backend/
├── app/
│   ├── models/
│   │   └── database_config.py        # [NEW] DatabaseConfig 模型
│   ├── schemas/
│   │   └── database_config.py        # [NEW] CRUD + TestResult schemas
│   ├── services/
│   │   └── database_config_service.py # [NEW] CRUD + test_connection + get_connections_by_ids
│   ├── routers/
│   │   └── databases.py              # [NEW] REST endpoints (CRUD + test)
│   ├── agents/
│   │   ├── base.py                   # [MODIFY] build_agent_graph 增加 database_ids/db_session
│   │   └── domains/data_analysis/
│   │       ├── agent.py              # [MODIFY] create_data_analysis_graph 接收 db_configs
│   │       └── tools/
│   │           └── database_query.py # [MODIFY] 动态工具工厂 create_database_tools()
│   ├── services/
│   │   └── chat_service.py           # [MODIFY] 查询 database_ids 对应连接传入 graph
│   └── main.py                       # [MODIFY] 注册 databases router
├── alembic/versions/
│   └── 005_add_database_configs.py   # [NEW] 迁移脚本
frontend/
├── src/
│   ├── api/
│   │   └── databases.ts              # [NEW] API 类型 + 调用
│   ├── stores/
│   │   └── databases.ts              # [NEW] Pinia store
│   ├── views/
│   │   ├── Databases.vue             # [NEW] 数据库连接管理页面
│   │   └── AgentCreate.vue           # [MODIFY] Step 4 Database 可选
│   ├── components/layout/
│   │   └── FloatingNav.vue           # [MODIFY] 新增 Database 导航
│   └── router/
│       └── index.ts                  # [MODIFY] 新增 /databases 路由
```

## 架构设计

```mermaid
graph TD
    A[用户创建数据库连接] --> B[DatabaseConfig 表存储加密连接信息]
    C[用户配置 Agent 时勾选数据库] --> D[agent.database_ids 记录关联]
    E[用户发送对话消息] --> F[chat_service 查询 agent.database_ids]
    F --> G[查询 DatabaseConfig 获取连接信息]
    G --> H[build_agent_graph 注入 db_configs]
    H --> I[create_database_tools 生成动态工具]
    I --> J[LLM 选择工具执行真实 SQL]
    J --> K[返回查询结果给用户]
    L[POST /databases/id/test] --> M[test_connection 验证连通性]
```

## 设计风格

延续项目现有的暗色调科技风格（Glassmorphism + 低调奢华），与 KnowledgeBases 页面保持一致。

## 页面规划

### 1. 数据库管理页（Databases.vue）

- **顶部标题区**：标题 "Databases" + 创建按钮
- **卡片列表区**：每个数据库连接一张卡片，显示名称、类型标签(MySQL/PostgreSQL/SQLite)、主机:端口/数据库名、状态指示灯、操作按钮(编辑/测试/删除)
- **创建/编辑弹窗**：表单含 name、db_type 下拉、host/port/database_name、username/password、description；底部"测试连接"和"保存"按钮
- **测试连接反馈**：弹窗内显示连接状态（成功绿色/失败红色 + 错误信息）

### 2. Agent 配置 Step 4 改造

- 将 "Other Resources" 中的 Database 从灰色 Coming Soon 改为与 Knowledge Bases 一致的可勾选卡片列表
- 每张卡片显示：数据库名、类型标签、主机:端口信息
- 勾选后卡片边框高亮（与知识库交互一致）

### 3. 侧边栏导航

- 在 Knowledge 和 Settings 之间新增 Database 导航项（Database 图标）

## SubAgent

- **code-explorer**: 在实现过程中探索跨文件依赖和调用链，确保模型、路由、服务的注册和引用正确无误