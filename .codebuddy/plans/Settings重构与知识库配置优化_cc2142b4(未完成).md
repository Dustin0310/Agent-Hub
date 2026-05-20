---
name: Settings重构与知识库配置优化
overview: 重构Settings页面（拆分为模型配置+API管理），在Settings中新增向量模型配置，知识库创建时选择预配置的向量模型而非手动输入，并在知识库创建/编辑弹窗中加入文档上传功能
todos:
  - id: backend-key-type
    content: "后端: LLMApiKey模型新增key_type字段 + Schema更新 + 路由支持key_type过滤 + 迁移脚本004"
    status: pending
  - id: backend-kb-embedding-key
    content: "后端: KnowledgeBase新增embedding_key_id字段 + Schema更新 + knowledge_base_service适配新字段"
    status: pending
    dependencies:
      - backend-key-type
  - id: frontend-settings-restructure
    content: "前端: ApiKeys.vue标签重组为两级(模型配置=对话模型+向量模型, API管理=Tokens+Docs) + 向量模型CRUD标签页"
    status: pending
  - id: frontend-apikeys-store
    content: "前端: apiKeys.ts新增key_type + store新增chatKeys/embeddingKeys计算属性 + 列表支持过滤"
    status: pending
  - id: frontend-kb-optimization
    content: "前端: KnowledgeBases创建/编辑弹窗中embedding配置改为向量模型下拉选择 + 加入文档上传区域"
    status: pending
    dependencies:
      - frontend-apikeys-store
      - backend-kb-embedding-key
  - id: integration-verify
    content: "端到端验证: 向量模型CRUD、知识库创建选择向量模型、知识库内上传文档、对话模型不受影响"
    status: pending
    dependencies:
      - frontend-kb-optimization
      - frontend-settings-restructure
---

## 用户需求

1. **Settings页面拆分**：将当前Settings（LLM Keys / API Tokens / API Docs）拆分为两个一级标签组：

- **模型配置**：含「对话模型」+「向量模型」两个子标签
- **API管理**：含「API Tokens」+「API Docs」两个子标签

2. **向量模型管理**：在Settings的模型配置中新增「向量模型」标签页，用户可以配置多个embedding模型（与对话模型相同的CRUD方式：名称、provider、API key、base_url、model_name）

3. **知识库配置优化**：

- 创建/编辑知识库时，embedding配置改为从下拉框选择已在Settings中配置好的向量模型（不再手动输入embedding_model文本和选择api_key_id）
- 创建/编辑知识库弹窗中增加文档上传功能（当前只能在点进详情后才能上传）

## 技术方案

### 核心设计：给LLMApiKey新增key_type字段

在现有`llm_api_keys`表中新增`key_type`字段（varchar(20)，默认值`chat`，可选值`chat`/`embedding`），用同一张表管理对话模型和向量模型，避免重复建表。所有现有记录自动为`chat`类型。

### 数据库变更

**迁移 004**：

- `llm_api_keys`表新增`key_type`列，默认`chat`
- `knowledge_bases`表新增`embedding_key_id`列（FK到llm_api_keys.id），原`api_key_id`+`embedding_model`字段保留但不再作为知识库配置入口

### 后端变更

- **models/api_key.py**: 新增`key_type`字段
- **schemas/api_key.py**: Create/Update/Response新增`key_type`字段
- **routers/api_keys.py**: 列表接口支持`?key_type=chat|embedding`查询参数过滤
- **models/knowledge_base.py**: 新增`embedding_key_id`字段
- **schemas/knowledge_base.py**: Create/Update新增`embedding_key_id`替代`api_key_id`+`embedding_model`的组合
- **services/knowledge_base_service.py**: `_embed_chunks()`和`_get_query_embedding()`改为通过`embedding_key_id`获取向量模型的key+model_name
- **alembic/versions/004_add_key_type.py**: 迁移脚本

### 前端变更

- **api/apiKeys.ts**: 新增key_type字段，列表接口支持key_type参数
- **stores/apiKeys.ts**: 新增chatKeys/embeddingKeys计算属性
- **views/ApiKeys.vue**: 标签重组为两级（模型配置=对话模型+向量模型，API管理=API Tokens+API Docs），向量模型标签页复用对话模型的CRUD UI，但创建时key_type=embedding
- **views/KnowledgeBases.vue**: 
- 创建/编辑弹窗中，将"API KEY + EMBEDDING MODEL"两个输入替换为单个"向量模型"下拉选择框（从apiKeys store中过滤key_type=embedding的列表）
- 创建/编辑弹窗中加入文件上传区域（支持多文件，.md/.pdf/.docx）
- **api/knowledgeBases.ts**: 更新KnowledgeBaseCreate接口