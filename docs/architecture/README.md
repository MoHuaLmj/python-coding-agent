# Coding Agent 架构文档

**更新日期**: 2026-04-28

## 1. 系统概述

Coding Agent 是一个基于 LangChain/LangGraph 的多 Agent 协作系统，使用 Electron + React 构建桌面应用。

### 1.1 核心组件

```
┌─────────────────────────────────────────────────────────────────┐
│                        Electron Desktop App                        │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                   Renderer Process (React)                 │    │
│  │  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐    │    │
│  │  │  Chat   │  │ Editor  │  │  Log    │  │  Task   │    │    │
│  │  │ Panel   │  │        │  │ Panel   │  │         │    │    │
│  │  └────┬────┘  └────┬────┘  └────┬────┘  └────┬────┘    │    │
│  │       └────────────┴────────────┴────────────┘          │    │
│  │                      Zustand Store                       │    │
│  └──────────────────────────┬──────────────────────────────┘    │
│                             │ IPC (contextBridge)                │
│  ┌──────────────────────────┴──────────────────────────────┐    │
│  │                   Main Process (Electron)                 │    │
│  │  ┌───────────┐  ┌───────────┐  ┌───────────────────┐      │    │
│  │  │  Window   │  │   IPC    │  │  Backend Runner   │      │    │
│  │  │ Manager   │  │ Handlers │  │  (spawn python)   │      │    │
│  │  └───────────┘  └───────────┘  └───────────────────────┘  │    │
│  └──────────────────────────┬───────────────────────────────┘    │
└──────────────────────────────┼────────────────────────────────────┘
                               │
         ┌─────────────────────┼─────────────────────┐
         │                     │                     │
    ┌────▼────┐          ┌─────▼─────┐        ┌────▼────┐
    │ FastAPI │          │   gRPC    │        │  File    │
    │  :8000  │          │  :50051   │        │ System   │
    └────┬────┘          └─────┬─────┘        └─────────┘
         │                     │
         └──────────┬──────────┘
                    │
           ┌────────┴────────┐
           │  LangGraph     │
           │  Agent System  │
           └───────┬────────┘
                   │
    ┌──────────────┼──────────────┐
    │              │              │
┌───▼───┐    ┌────▼────┐   ┌────▼────┐
│Coder  │    │Reviewer │   │Terminal │
│Agent  │    │  Agent  │   │  Agent  │
└───────┘    └─────────┘   └─────────┘
```

### 1.2 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| 前端框架 | Electron 28.x + React 18 | 桌面应用框架 |
| UI 组件 | Ant Design 5.x | React UI 库 |
| 代码编辑器 | Monaco Editor | VS Code 同款编辑器 |
| 状态管理 | Zustand | 轻量级状态管理 |
| 后端框架 | FastAPI + gRPC | 高性能 Python 服务 |
| Agent 框架 | LangChain + LangGraph | 多 Agent 编排 |
| LLM | DeepSeek V4 Pro | OpenAI 兼容接口 |

## 2. 前端架构

### 2.1 目录结构

```
frontend/
├── electron/           # Electron 主进程
│   ├── main.ts         # 主进程入口
│   ├── preload.ts      # 预加载脚本 (contextBridge)
│   └── ipc/handlers.ts # IPC 消息处理
│
└── src/                # React 应用
    ├── components/     # UI 组件
    │   ├── Chat/       # 聊天面板
    │   ├── Editor/     # Monaco 编辑器
    │   ├── Layout/     # 布局组件
    │   ├── Log/        # 日志面板
    │   └── Task/       # 任务管理
    │
    ├── hooks/          # React Hooks
    │   ├── useElectron.ts      # Electron API 封装
    │   ├── useBackend.ts       # 后端连接管理
    │   └── useWindowControls.ts # 窗口控制
    │
    ├── services/       # 服务层
    │   └── grpc/       # API 客户端
    │
    ├── store/          # Zustand 状态
    │
    └── pages/          # 页面组件
```

### 2.2 IPC 通信

Electron 使用 `contextBridge` 在主进程和渲染进程之间安全通信：

```typescript
// preload.ts
contextBridge.exposeInMainWorld('electronAPI', {
  file: {
    read: (options) => ipcRenderer.invoke('file:read', options),
    write: (options) => ipcRenderer.invoke('file:write', options),
    list: (options) => ipcRenderer.invoke('file:list', options),
    tree: (options) => ipcRenderer.invoke('file:tree', options),
    search: (options) => ipcRenderer.invoke('file:search', options),
  },
  backend: {
    command: (options) => ipcRenderer.invoke('backend:command', options),
  },
  window: {
    minimize: () => ipcRenderer.send('window:minimize'),
    maximize: () => ipcRenderer.send('window:maximize'),
    close: () => ipcRenderer.send('window:close'),
  },
  // ...
});
```

### 2.3 状态管理

使用 Zustand 进行状态管理，分为多个 Store：

| Store | 用途 |
|-------|------|
| useSessionStore | 会话和消息管理 |
| useAgentStore | Agent 状态管理 |
| useLogStore | 日志管理 |
| useFileStore | 文件树和打开的文件 |
| useUIStore | UI 状态（侧边栏、面板） |

## 3. 后端架构

### 3.1 目录结构

```
backend/
└── src/coding_agent/
    ├── agent/          # Agent 系统
    │   ├── base.py     # BaseAgent 抽象类
    │   ├── commander.py # Commander Agent
    │   ├── coder.py    # Coder Agent
    │   ├── reviewer.py  # Reviewer Agent
    │   ├── terminal.py # Terminal Agent
    │   ├── state.py    # LangGraph 状态
    │   ├── edges.py    # 边路由逻辑
    │   ├── workflow.py # LangGraph 工作流
    │   └── checkpoints.py # Checkpoint 持久化
    │
    ├── api/            # FastAPI 路由
    │   ├── main.py     # FastAPI 应用
    │   └── routes/     # API 路由
    │
    ├── grpc/           # gRPC 服务
    │   ├── servicers/  # Service 实现
    │   └── generated/  # Proto 生成文件
    │
    ├── llm/            # LLM 接口
    │   ├── provider.py # 抽象接口
    │   └── deepseek.py # DeepSeek 实现
    │
    ├── storage/        # 存储模块
    │   ├── memory_store.py   # 内存存储
    │   └── file_store.py     # 文件持久化
    │
    └── tools/          # 工具实现
        ├── file_tool.py  # 文件工具
        ├── git_tool.py   # Git 工具
        └── shell_tool.py # Shell 工具
```

### 3.2 Agent 系统

#### 3.2.1 BaseAgent

所有 Agent 的基类，提供 think/act/execute 生命周期：

```python
class BaseAgent(ABC):
    async def think(self, context) -> dict:
        """分析任务，决定行动"""
        pass

    async def act(self, plan) -> list:
        """执行计划"""
        pass

    async def execute(self, context) -> dict:
        """执行完整流程"""
        pass
```

#### 3.2.2 Agent 类型

| Agent | 职责 |
|-------|------|
| Commander | 理解用户请求，分解任务，委托给子 Agent |
| Coder | 编写和修改代码 |
| Reviewer | 审查代码质量和正确性 |
| Terminal | 执行 Shell 命令 |
| Searcher | (预留) 搜索代码和文档 |
| Tester | (预留) 运行测试 |

#### 3.2.3 工作流

```
User Input
    │
    ▼
Commander.think()
    │ 分析任务，创建计划
    ▼
Commander.delegate() ──► Coder / Reviewer / Terminal
                           │
                           ▼
                        SubAgent.execute()
                           │
                           ▼
                    Commander.aggregate_results()
                           │
                           ▼
                       Final Response
```

### 3.3 gRPC 服务

#### 3.3.1 AgentService

| RPC | 说明 |
|-----|------|
| CreateSession | 创建新会话 |
| GetSession | 获取会话 |
| ListSessions | 列出所有会话 |
| DeleteSession | 删除会话 |
| SendMessage | 发送消息 |
| StreamMessages | 消息流 |
| CreateTask | 创建任务 |
| GetTask | 获取任务 |
| CancelTask | 取消任务 |
| PauseTask | 暂停任务 |
| ResumeTask | 恢复任务 |
| GetAgentStatus | 获取 Agent 状态 |
| ListActiveAgents | 列出活跃 Agent |

#### 3.3.2 ToolService

| RPC | 说明 |
|-----|------|
| FileRead | 读取文件 |
| FileWrite | 写入文件 |
| FileList | 列出目录 |
| FileSearch | 搜索文件 |
| FileTree | 获取文件树 |
| ShellExecute | 执行 Shell 命令 |
| GitStatus | Git 状态 |
| GitLog | Git 日志 |
| GitDiff | Git 差异 |
| GitCommit | Git 提交 |
| TestRun | 运行测试 |

### 3.4 存储

#### 3.4.1 MemoryStore

内存存储，用于快速访问：

```python
class MemoryStore:
    def create_session(self, project_path) -> Session
    def get_session(self, session_id) -> Optional[Session]
    def list_sessions(self) -> list
    def delete_session(self, session_id) -> bool
    def create_message(self, session_id, role, content) -> Message
    def create_task(self, session_id, task_type, description) -> Task
```

#### 3.4.2 FileStore

文件持久化，基于 JSON：

- 存储路径: `~/.coding-agent/sessions/`
- 每个会话一个 JSON 文件
- 包含消息、任务、状态

## 4. Proto 定义

### 4.1 会话模型

```protobuf
message Session {
  string id = 1;
  string project_path = 2;
  string created_at = 3;
  string updated_at = 4;
  repeated Message messages = 5;
  repeated Task tasks = 6;
  SessionState state = 7;
}

message Message {
  string id = 1;
  string role = 2;
  string content = 3;
  int64 timestamp = 4;
  map<string, string> metadata = 5;
}

message Task {
  string id = 1;
  string type = 2;
  string status = 3;
  string description = 4;
  repeated Step steps = 5;
  int32 current_step = 6;
  string error = 7;
}
```

### 4.2 工具模型

```protobuf
message FileReadRequest {
  string file_path = 1;
  int32 start_line = 2;
  int32 end_line = 3;
}

message FileReadResponse {
  bool success = 1;
  string content = 2;
  string error = 3;
  FileInfo file_info = 4;
}

message ShellExecuteRequest {
  string command = 1;
  string working_directory = 2;
  int32 timeout_seconds = 3;
  map<string, string> env = 4;
}

message ShellExecuteResponse {
  bool success = 1;
  int32 exit_code = 2;
  string stdout = 3;
  string stderr = 4;
  int64 duration_ms = 5;
}
```

## 5. 启动流程

### 5.1 开发模式

```bash
# 终端 1: 启动后端
cd backend
uvicorn coding_agent.api.main:app --reload --port 8000

# 终端 2: 启动 gRPC (可选)
cd backend
python -m coding_agent.grpc.start_server --port 50051

# 终端 3: 启动前端
cd frontend
npm run dev
```

### 5.2 生产模式

Electron 应用启动时：
1. Main Process 启动
2. 启动后端 Python 服务 (spawn)
3. 等待后端就绪
4. 加载 React 应用
5. 建立 IPC 连接

## 6. 错误处理

### 6.1 前端错误处理

- API 请求失败时显示错误提示
- 使用 localStorage 作为降级方案
- 自动重连机制

### 6.2 后端错误处理

- 所有 RPC 返回错误状态码
- 日志记录完整错误信息
- 异常不会导致服务崩溃

## 7. 扩展性

### 7.1 添加新的 Agent

1. 继承 `BaseAgent`
2. 实现 `think()` 和 `act()` 方法
3. 在 `CommanderAgent` 中注册

### 7.2 添加新的工具

1. 在 `tools/` 目录创建新工具类
2. 实现工具方法
3. 在 gRPC `ToolService` 中添加端点

### 7.3 添加新的 API

1. 在 `api/routes/` 中添加路由文件
2. 在 `main.py` 中注册路由
3. 更新前端 client.ts 中的调用