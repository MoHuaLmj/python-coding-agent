# Coding Agent 项目待实现内容

## 更新日期
2026-04-27

## 项目概述

Coding Agent 是一个类似 Codex 的桌面应用，使用 LangChain/LangGraph 构建多 Agent 协作系统。

- **前端**: Electron + React + Ant Design + Monaco Editor
- **后端**: Python FastAPI + gRPC
- **Agent**: 基于 LangGraph 的星型拓扑多 Agent 架构
- **LLM**: OpenAI 兼容接口 (DeepSeek V4 Pro)
- **存储**: Redis + 文件系统

---

## 一、后端待实现内容

### 1.1 LangGraph 状态机 (核心)

| 组件 | 文件 | 说明 |
|------|------|------|
| Agent 状态流转 | `agent/state.py` | 定义 AgentState 图节点 |
| 工作流边定义 | `agent/edges.py` | Agent 之间的转换逻辑 |
| 状态检查点 | `agent/checkpoints.py` | LangGraph checkpoint 集成 |

**需要实现**:
- `AgentState` dataclass 包含: messages, task, current_agent, result
- `think_node()` - LLM 思考节点
- `act_node()` - 执行动作节点
- `route_function()` - 边路由逻辑

### 1.2 Commander ↔ 子Agent 通信

| 组件 | 文件 | 说明 |
|------|------|------|
| 任务委托机制 | `agent/commander.py` | delegate() 需要调用子 Agent |
| 结果聚合 | `agent/commander.py` | aggregate_results() 需要完整实现 |
| Agent 消息传递 | `agent/messaging.py` | 跨 Agent 消息队列 |

**需要实现**:
- Commander 调用 CoderAgent/ReviewerAgent/TerminalAgent 的完整流程
- 异步任务队列管理
- 结果收集和汇总

### 1.3 DeepSeek LLM 实际集成

| 组件 | 文件 | 说明 |
|------|------|------|
| Provider 完整实现 | `llm/deepseek.py` | 需要测试实际 API 调用 |
| API 密钥管理 | `llm/config.py` | 环境变量和配置 |
| 流式响应 | `llm/stream.py` | astream() 实现 |

**需要实现**:
- 实际发送请求到 DeepSeek API
- 错误处理和重试逻辑
- Token 计算和限制

### 1.4 会话持久化 (文件存储)

| 组件 | 文件 | 说明 |
|------|------|------|
| 文件存储路径 | `storage/file_store.py` | `~/.coding-agent/` 下的目录结构 |
| 会话序列化 | `storage/session_persistence.py` | JSON 序列化会话 |
| 文件备份 | `storage/backup.py` | 定期备份机制 |

**需要实现**:
- 按 session/project 组织目录
- 大文件管理 (代码文件 > 1MB)
- 清理策略 (保留最近 N 个会话)

### 1.5 真正的 gRPC 服务启动

| 组件 | 文件 | 说明 |
|------|------|------|
| 服务启动脚本 | `grpc/start_server.py` | 独立的 gRPC 启动入口 |
| Proto 编译 | `scripts/generate_proto.sh` | 生成 Python gRPC 代码 |
| TLS/认证 | `grpc/auth.py` | 服务间认证 (可选) |

**需要实现**:
- 使用 `grpc.aio.server()` 启动真实服务
- Proto 生成的 stub 集成
- 服务注册和发现

---

## 二、前端待实现内容

### 2.1 gRPC Client 实际连接

| 组件 | 文件 | 说明 |
|------|------|------|
| gRPC 连接管理 | `services/grpc/connection.ts` | 连接池和重连 |
| 双向流 | `services/grpc/stream.ts` | 日志和状态推送 |
| Proto 生成 | `services/grpc/generated/` | TypeScript 类型 |

**需要实现**:
- 连接到 `localhost:50051`
- 实现 `createSession`, `SendMessage`, `CreateTask` 等 RPC
- 订阅日志流和状态更新

### 2.2 Electron IPC 集成

| 组件 | 文件 | 说明 |
|------|------|------|
| IPC Hook | `hooks/useElectron.ts` | React hook 封装 electronAPI |
| Backend 状态 | `hooks/useBackend.ts` | 监听后端状态 |
| 窗口控制 | `hooks/useWindowControls.ts` | 最小化/最大化等 |

**需要实现**:
- 组件使用 `window.electronAPI` 通信
- 错误处理和重连
- 事件监听清理

### 2.3 FileTool 文件树实现

| 组件 | 文件 | 说明 |
|------|------|------|
| 文件树读取 | `services/fileService.ts` | 读取目录结构 |
| 文件内容读取 | `services/fileService.ts` | 读取文件内容 |
| 文件搜索 | `services/fileService.ts` | glob 搜索 |

**需要实现**:
- 递归扫描目录
- 过滤隐藏文件 (`.git`, `node_modules`)
- 大文件处理 (> 1MB 警告)

### 2.4 Task 执行 UI

| 组件 | 文件 | 说明 |
|------|------|------|
| 任务列表 | `components/Task/TaskList.tsx` | 显示所有任务 |
| 任务控制 | `components/Task/TaskControls.tsx` | 暂停/恢复/终止 |
| 任务进度 | `components/Task/TaskProgress.tsx` | 步骤进度条 |

**需要实现**:
- 任务列表展示
- 暂停/恢复/终止控制
- 实时进度更新

### 2.5 前端测试覆盖

| 测试文件 | 说明 |
|----------|------|
| `__tests__/store.test.ts` | Zustand store 测试 |
| `__tests__/components.test.tsx` | React 组件测试 |
| `__tests__/grpc.test.ts` | gRPC client 测试 |

**需要实现**:
- Store 状态测试
- 组件渲染测试
- mock electronAPI 测试

---

## 三、关键缺失项

### 3.1 gRPC 双向流

- 日志实时推送 (frontend ← backend)
- Agent 状态更新推送
- 任务进度推送

### 3.2 任务执行循环

```
User Input → Commander.think() → Commander.delegate()
                                    ↓
              ┌─────────────────────┼─────────────────────┐
              ↓                     ↓                     ↓
          CoderAgent           ReviewerAgent         TerminalAgent
              ↓                     ↓                     ↓
          execute()             execute()             execute()
              ↓                     ↓                     ↓
          result                 result               result
              ↓                     ↓                     ↓
          Commander.aggregate_results()
                                    ↓
                              Final Response
```

### 3.3 Proto 代码生成

```bash
# 需要执行的 proto 编译
protoc --proto_path=shared/proto \
       --python_out=backend/src/coding_agent/grpc/generated \
       --grpc_python_out=backend/src/coding_agent/grpc/generated \
       shared/proto/agent.proto
```

### 3.4 前端 Electron 集成流程

```
User Action → React Component
                    ↓
            window.electronAPI
                    ↓
            IPC Main Process
                    ↓
            Backend Python (uvicorn)
                    ↓
            FastAPI / gRPC Server
                    ↓
            Redis / File Storage
```

---

## 四、测试状态

### 后端测试 (Commander worktree)
- ✅ 163 tests passing
- ❌ 缺少 LangGraph 集成测试
- ❌ 缺少端到端测试

### 前端测试
- ✅ 20 tests passing (electron.test.ts)
- ❌ 缺少组件测试
- ❌ 缺少 store 测试

---

## 五、快捷命令

```bash
# 启动后端
cd backend && uvicorn coding_agent.api.main:app --reload --port 8000

# 启动 gRPC 服务
cd backend && python -m coding_agent.grpc.start_server

# 启动前端 (开发)
cd frontend && npm run dev

# 启动 Electron (构建后)
electron dist/

# 运行后端测试
cd backend && pytest tests/ -v

# 运行前端测试
cd frontend && npm test
```

---

## 六、环境变量

```bash
# 后端
DEEPSEEK_API_KEY=xxx
DEEPSEEK_API_BASE=https://api.deepseek.com
REDIS_URL=redis://localhost:6379
GRPC_PORT=50051

# 前端
VITE_API_URL=http://localhost:8000
VITE_GRPC_HOST=localhost
VITE_GRPC_PORT=50051
```

---

## 七、架构图

```
┌─────────────────────────────────────────────────────────────┐
│                     Electron Desktop App                      │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────────────┐  │
│  │  Chat   │  │ Editor  │  │  Log    │  │    File Tree    │  │
│  │ Panel   │  │ (Monaco)│  │ Panel   │  │                 │  │
│  └────┬────┘  └────┬────┘  └────┬────┘  └────────┬────────┘  │
│       │            │            │               │          │
│       └────────────┴────────────┴───────────────┘          │
│                          │                                   │
│                    Zustand Store                             │
│                          │                                   │
│              ┌──────────┴──────────┐                        │
│              │   electronAPI IPC   │                        │
│              └──────────┬──────────┘                        │
└─────────────────────────┼───────────────────────────────────┘
                          │
              ┌───────────┴───────────┐
              │   Main Process (IPC)  │
              └───────────┬───────────┘
                          │
         ┌────────────────┼────────────────┐
         │                │                │
    ┌────▼────┐    ┌─────▼─────┐    ┌────▼────┐
    │ Window  │    │  Backend  │    │  Agent  │
    │ Manager │    │ Controller│    │   CMD   │
    └─────────┘    └─────┬─────┘    └─────────┘
                         │
              ┌──────────┴──────────┐
              │   FastAPI Server    │
              │      :8000         │
              └──────────┬──────────┘
                         │
         ┌───────────────┼───────────────┐
         │               │               │
    ┌────▼────┐    ┌─────▼─────┐   ┌───▼───┐
    │  gRPC   │    │  Redis    │   │ File  │
    │ Server  │    │           │   │Store  │
    │ :50051  │    └───────────┘   └───────┘
    └─────────┘
```

---

## 八、下一步行动

### 优先级 1 (核心功能)
1. **gRPC Client 连接** - 连接后端 50051 端口
2. **任务执行循环** - Commander 调用子 Agent
3. **LangGraph 状态机** - Agent 状态流转

### 优先级 2 (重要功能)
4. **DeepSeek 集成** - 实际 API 调用
5. **Electron IPC 集成** - 组件使用 electronAPI
6. **会话文件持久化** - 文件存储

### 优先级 3 (完善)
7. **前端测试覆盖** - 组件和 store 测试
8. **Task 执行 UI** - 任务控制界面
9. **Proto 代码生成** - 完整的 protobuf