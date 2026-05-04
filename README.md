# asyncio-demo

基于 FastAPI + asyncio 的智能助手网关示例项目，模拟用户 query 进入后进行意图识别、Tool 路由、异步并发调用和结果聚合。

## 项目结构

```text
agent_gateway/
├── app/
│   ├── main.py
│   ├── router.py
│   ├── engine.py
│   ├── registry.py
│   ├── schemas.py
│   └── tools/
├── scripts/
├── tests/
├── config.py
├── requirements.txt
└── run.py
```

## 亮点

- 使用 `asyncio.TaskGroup` 结构化并发调用多个 Tool
- 使用 `asyncio.Semaphore` 控制最大并发数
- 使用 `asyncio.wait_for` 实现单 Tool 超时控制
- Tool 异常隔离，支持部分成功 `partial_success`
- 通过 `BaseTool` 和 `ToolRegistry` 实现可扩展 Tool 架构
- 支持将 Mimo LLM API 作为真实远程 Tool 接入

## 运行

```powershell
cd agent_gateway
python -m pip install -r requirements.txt
python run.py
```

如果要启用 Mimo LLM Tool，请配置环境变量或 `.env`：

```env
AGENT_GATEWAY_MIMO_API_KEY=your_api_key
AGENT_GATEWAY_MIMO_BASE_URL=https://token-plan-cn.xiaomimimo.com/v1
AGENT_GATEWAY_MIMO_MODEL=mimo-chat
```

访问：

- `http://127.0.0.1:8000/docs`
- `http://127.0.0.1:8000/health`

## 测试

```powershell
cd agent_gateway
python -m pytest -q
python scripts/compare_concurrency.py
```
