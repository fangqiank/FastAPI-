# FastApiAgent

基于 Python 3.13 + FastAPI 的分层架构后端，面向 AI Agent / RAG 场景。当前所有数据存储为 InMemory 实现，架构已支持无缝替换为真实数据库和向量库。

A layered FastAPI backend for AI Agent / RAG scenarios. All storage is InMemory by default, designed for easy swap to production databases.

![Architecture](FastApiAgent-architecture.svg)

## Tech Stack

| 组件 | 技术 |
|------|------|
| Web 框架 | FastAPI 0.115+ |
| ASGI 服务器 | Uvicorn |
| 数据校验 | Pydantic v2 |
| 配置管理 | pydantic-settings |
| 异步任务 | asyncio.Queue + Worker |
| 向量存储 | InMemory（可替换 Milvus/Qdrant/pgvector） |

## 架构

分层架构，依赖方向：`api` → `services` → `repositories`，通过 `core/deps.py` 的 DI 单例连接。

```
api/         路由层 — 接收请求，DI 注入 Service
schemas/     校验层 — Pydantic 请求/响应模型
services/    业务层 — 编排流程，依赖 Protocol 接口
repositories/存储层 — InMemory 实现，遵循 Protocol 契约
  protocols.py  接口定义（依赖倒置）
core/        基础设施 — 配置、DI、异常、中间件、Embedding
workers/     后台任务 — asyncio.Queue Worker
models/      领域模型 — 纯 Python 类（非 Pydantic）
```

### 模块职责

| 模块 | 关键文件 | 职责 |
|------|----------|------|
| api | health, rag, documents, tasks, runs | 路由定义，请求分发 |
| schemas | requests.py, responses.py | Pydantic 输入校验 + 输出契约 |
| services | rag_service, document_service, task_service, run_service | 业务逻辑编排 |
| repositories | protocols + 4 个 InMemory 实现 | 数据存储，Protocol 接口约束 |
| core | config, deps, exceptions, middleware, embedding | 配置、DI、异常、日志、向量生成 |
| workers | background | asyncio.Queue 后台任务队列 |
| models | entities | Run→Step→ToolCall 三层嵌套领域模型 |

### 数据流

```
客户端请求
  → FastAPI Router（api/） + Pydantic 校验（schemas/）
  → Service 业务编排（services/）
  → Protocol 接口（repositories/protocols.py）
  → InMemory 存储实现（repositories/）
```

### 领域模型

```
Run (一次 Agent 执行)
 ├── agent_name, status, input, output
 └── steps: list[Step]
      ├── name, status, input, output
      └── tool_calls: list[ToolCall]
           ├── tool_name, arguments
           └── result
Document  --  知识库文档（file_name, content, chunk_count, status）
TaskItem  --  异步任务（type, status, progress, result）
```

## Quick Start

```bash
# 安装依赖
pip install -r requirements.txt

# 启动开发服务器（端口 5200）
uvicorn app.main:app --reload --port 5200

# 安装开发依赖
pip install -e ".[dev]"
```

Swagger UI: http://localhost:5200/docs

## API Endpoints

| 方法 | 路径 | 状态码 | 说明 |
|------|------|--------|------|
| GET | `/health` | 200 | 健康检查（含各组件状态和响应时间） |
| POST | `/rag/query` | 200 | RAG 检索增强问答 |
| POST | `/documents/upload` | 202 | 文档上传，后台异步处理 |
| POST | `/tasks` | 202 | 创建异步任务 |
| GET | `/tasks/{task_id}` | 200 | 查询任务状态 |
| GET | `/runs/{run_id}/trace` | 200 | 查询 Agent 执行轨迹 |

## Example Requests

### RAG 问答

```bash
curl -X POST http://localhost:5200/rag/query \
  -H "Content-Type: application/json" \
  -d '{"query": "什么是RAG？", "top_k": 5}'
```

### 文档上传

```bash
curl -X POST http://localhost:5200/documents/upload \
  -F "file=@doc.txt"
```

### 查询任务状态

```bash
curl http://localhost:5200/tasks/{task_id}
```

### 查询执行轨迹

```bash
curl http://localhost:5200/runs/{run_id}/trace
```

## 配置

通过环境变量配置，前缀 `FASTAPI_`，支持 `.env` 文件：

| 环境变量 | 默认值 | 说明 |
|----------|--------|------|
| `FASTAPI_APP_NAME` | FastApi | 应用名称 |
| `FASTAPI_DEBUG` | true | 调试模式 |
| `FASTAPI_WORKER_COUNT` | 2 | 后台 Worker 数量 |
| `FASTAPI_MAX_UPLOAD_SIZE_BYTES` | 10485760 | 文件上传大小限制（10MB） |
| `FASTAPI_VECTOR_DB_PROVIDER` | inmemory | 向量数据库类型 |

## License

MIT
