# 智能助手网关（Agent Gateway）项目计划

## Context

为准备vivo蓝心小v AI算法工程师实习岗位，设计一个融合asyncio + FastAPI的完整异步服务项目。项目模拟手机助手的核心架构：接收用户query → 意图识别 → 路由到不同tool → 异步并发调用 → 结果聚合返回。

## 项目结构

```
agent_gateway/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI应用入口、生命周期、中间件
│   ├── schemas.py            # Pydantic模型定义（请求/响应）
│   ├── dependencies.py       # FastAPI依赖注入（配置、限速器、连接池）
│   ├── router.py             # 智能路由模块：意图识别 + tool分发
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── base.py           # 抽象基类 BaseTool
│   │   ├── weather.py        # 天气查询tool（模拟外部API）
│   │   ├── search.py         # 搜索tool（模拟召回服务）
│   │   └── calculator.py     # 计算tool（纯本地逻辑）
│   ├── engine.py             # 并发执行引擎：Semaphore + Queue + TaskGroup
│   └── middleware.py         # 日志中间件、耗时统计中间件
├── config.py                 # 配置管理（Pydantic Settings）
├── run.py                    # 启动入口
└── requirements.txt
```

## 各文件职责 & 教授的核心概念

### 1. `config.py` — 配置管理
- **概念**: Pydantic BaseSettings、环境变量读取
- **内容**: 服务端口、并发限制、超时时间、tool配置等

### 2. `app/schemas.py` — 数据模型
- **概念**: Pydantic BaseModel、类型注解、嵌套模型、Field验证
- **内容**:
  - `QueryRequest`: 用户请求（query文本、tool偏好、优先级）
  - `ToolResult`: 单个tool返回结果
  - `QueryResponse`: 聚合后的最终响应（含耗时、各tool结果）

### 3. `app/tools/base.py` — 抽象Tool基类
- **概念**: ABC抽象基类、Protocol、async方法定义
- **内容**: 定义 `BaseTool` 抽象类，要求子类实现 `execute()` 和 `can_handle()` 方法

### 4. `app/tools/weather.py` / `search.py` / `calculator.py` — 具体Tool实现
- **概念**: 继承、async HTTP调用（httpx）、模拟外部API延迟
- **内容**: 每个tool实现不同的业务逻辑，用 `asyncio.sleep` + 随机延迟模拟真实API调用

### 5. `app/engine.py` — 并发执行引擎（核心）
- **概念**:
  - `asyncio.Semaphore` — 控制最大并发数
  - `asyncio.Queue` — 任务队列，按优先级调度
  - `asyncio.TaskGroup` — 结构化并发执行多个tool
  - `asyncio.wait_for` — 单个tool超时控制
  - `asyncio.TimeoutError` — 超时异常处理
- **内容**:
  - `ExecutionEngine` 类，封装并发调度逻辑
  - 支持：并发限制、单tool超时、整体超时、结果聚合

### 6. `app/router.py` — 智能路由
- **概念**: 意图匹配逻辑、async函数、类型注解
- **内容**: 根据用户query关键词/模式匹配，决定调用哪些tool，支持多tool并行调用

### 7. `app/dependencies.py` — 依赖注入
- **概念**: FastAPI Depends、依赖层级、单例模式（lru_cache）
- **内容**: 注入配置、引擎实例、tool注册表

### 8. `app/middleware.py` — 中间件
- **概念**: Starlette BaseHTTPMiddleware、请求/响应拦截
- **内容**:
  - 请求日志中间件（记录method、path、耗时）
  - 耗时统计中间件（在响应头中注入处理时间）

### 9. `app/main.py` — 应用入口
- **概念**:
  - FastAPI应用创建
  - `lifespan` 上下文管理器（启动/关闭事件）
  - 路由注册
  - 中间件挂载
  - 异常处理器
- **内容**: 组装所有模块，暴露API端点

### 10. `run.py` — 启动脚本
- **概念**: uvicorn启动、reload模式

## API端点设计

| Method | Path | 功能 |
|--------|------|------|
| POST | `/query` | 核心接口：接收query，路由+并发执行，返回聚合结果 |
| GET | `/tools` | 列出已注册的tool及状态 |
| GET | `/health` | 健康检查 |

## 核心调用流程

```
用户POST /query
  → middleware记录请求
  → 依赖注入：加载配置、引擎、tool注册表
  → router.can_handle() 匹配query意图，选择tool列表
  → engine.execute() 并发调用选中的tool
      → Semaphore限制并发数
      → TaskGroup结构化并发
      → wait_for控制单tool超时
  → 聚合结果，返回QueryResponse
  → middleware记录耗时
```

## 技术栈

- **FastAPI** — Web框架
- **uvicorn** — ASGI服务器
- **Pydantic** — 数据验证
- **httpx** — 异步HTTP客户端（调用外部tool API）
- **asyncio** — 并发控制原语

## 验证方式

1. `pip install fastapi uvicorn httpx pydantic`
2. `python run.py` 启动服务
3. 用curl/httpie测试：
   - `POST /query` 带不同query，验证路由和并发执行
   - 观察日志中间件输出的耗时
   - 故意传入超时场景，验证超时处理
   - 并发发送多个请求，验证Semaphore限流效果
4. 访问 `/docs` 查看自动生成的Swagger文档
