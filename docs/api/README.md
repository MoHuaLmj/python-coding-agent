# Coding Agent API 文档

**更新日期**: 2026-04-28

## 1. 概述

Coding Agent 提供两套 API：
- **REST API** (FastAPI): 用于前端通信，默认端口 8000
- **gRPC API**: 用于服务间通信，默认端口 50051

## 2. REST API

基础 URL: `http://localhost:8000`

### 2.1 健康检查

**GET** `/health`

检查服务状态

**响应**
```json
{
  "status": "healthy",
  "version": "0.1.0"
}
```

### 2.2 会话 API

#### 创建会话

**POST** `/api/sessions/`

**请求体**
```json
{
  "project_path": "/path/to/project",
  "options": {}
}
```

**响应**
```json
{
  "session_id": "uuid",
  "project_path": "/path/to/project",
  "created_at": "2026-04-28T00:00:00"
}
```

#### 获取会话

**GET** `/api/sessions/{session_id}`

**响应**
```json
{
  "id": "uuid",
  "project_path": "/path/to/project",
  "created_at": "2026-04-28T00:00:00",
  "updated_at": "2026-04-28T00:00:00",
  "messages": [],
  "tasks": [],
  "state": {}
}
```

#### 列出会话

**GET** `/api/sessions/`

**查询参数**
- `project_path` (可选): 过滤项目

**响应**
```json
{
  "sessions": [...],
  "total": 10
}
```

#### 删除会话

**DELETE** `/api/sessions/{session_id}`

**响应**
```json
{
  "success": true
}
```

#### 发送消息

**POST** `/api/sessions/message`

**请求体**
```json
{
  "session_id": "uuid",
  "content": "Hello, Agent!",
  "type": "user"
}
```

**响应**
```json
{
  "message_id": "uuid",
  "timestamp": 1714281600000
}
```

### 2.3 Agent API

#### 获取 Agent 状态

**GET** `/api/agents/status`

**查询参数**
- `agent_type`: Agent 类型 (默认: commander)

**响应**
```json
{
  "agent_type": "commander",
  "status": "idle",
  "session_id": "",
  "current_task_id": ""
}
```

#### 列出所有 Agent

**GET** `/api/agents/status/all`

**响应**
```json
{
  "agents": [
    { "type": "commander", "status": "idle" },
    { "type": "coder", "status": "idle" },
    { "type": "reviewer", "status": "idle" },
    { "type": "terminal", "status": "idle" }
  ]
}
```

#### 设置 Agent 状态

**POST** `/api/agents/status`

**请求体**
```json
{
  "agent_type": "coder",
  "status": "executing",
  "session_id": "uuid",
  "task_id": "uuid"
}
```

**响应**
```json
{
  "success": true
}
```

#### 获取 Agent 类型列表

**GET** `/api/agents/types`

**响应**
```json
{
  "types": [
    { "type": "commander", "description": "COMMANDER" },
    { "type": "coder", "description": "CODER" },
    { "type": "reviewer", "description": "REVIEWER" },
    { "type": "terminal", "description": "TERMINAL" },
    { "type": "searcher", "description": "SEARCHER" },
    { "type": "tester", "description": "TESTER" }
  ]
}
```

### 2.4 工具 API

#### 读取文件

**POST** `/api/tools/file/read`

**请求体**
```json
{
  "file_path": "/path/to/file.py",
  "start_line": 1,
  "end_line": 100
}
```

**响应**
```json
{
  "success": true,
  "content": "file contents..."
}
```

#### 写入文件

**POST** `/api/tools/file/write`

**请求体**
```json
{
  "file_path": "/path/to/file.py",
  "content": "new content",
  "create_dirs": false
}
```

**响应**
```json
{
  "success": true
}
```

#### 列出目录

**GET** `/api/tools/file/list`

**查询参数**
- `directory`: 目录路径
- `recursive`: 是否递归 (默认: false)

**响应**
```json
{
  "success": true,
  "files": [
    { "path": "/path/to/file1.py", "size": 1024 },
    { "path": "/path/to/file2.py", "size": 2048 }
  ]
}
```

#### 搜索文件

**POST** `/api/tools/file/search`

**请求体**
```json
{
  "directory": "/path/to/search",
  "pattern": "*.py",
  "case_sensitive": false,
  "regex": false,
  "file_types": ["py", "ts"]
}
```

**响应**
```json
{
  "success": true,
  "matches": [
    {
      "file_path": "/path/to/file.py",
      "line_number": 10,
      "line_content": "def foo():"
    }
  ]
}
```

#### 获取文件树

**GET** `/api/tools/file/tree`

**查询参数**
- `root_path`: 根路径
- `max_depth`: 最大深度 (默认: 10)

**响应**
```json
{
  "success": true,
  "tree": {
    "name": "project",
    "path": "/path/to/project",
    "is_directory": true,
    "children": [...]
  }
}
```

#### 执行 Shell 命令

**POST** `/api/tools/shell/execute`

**请求体**
```json
{
  "command": "ls -la",
  "working_directory": "/path/to/project",
  "timeout_seconds": 30
}
```

**响应**
```json
{
  "exit_code": 0,
  "stdout": "...",
  "stderr": "",
  "duration_ms": 50
}
```

#### Git 状态

**POST** `/api/tools/git/status`

**请求体**
```json
{
  "repo_path": "/path/to/repo"
}
```

**响应**
```json
{
  "success": true,
  "files": [
    { "path": "file.py", "status": "modified", "staged": false }
  ],
  "current_branch": "main",
  "ahead": 0,
  "behind": 0
}
```

#### Git 日志

**POST** `/api/tools/git/log`

**请求体**
```json
{
  "repo_path": "/path/to/repo"
}
```

**响应**
```json
{
  "success": true,
  "commits": [
    {
      "hash": "abc123",
      "message": "feat: add new feature",
      "author": "Dev",
      "email": "dev@example.com",
      "date": "2026-04-28T00:00:00"
    }
  ]
}
```

#### Git 差异

**POST** `/api/tools/git/diff`

**请求体**
```json
{
  "repo_path": "/path/to/repo"
}
```

**响应**
```json
{
  "success": true,
  "diff": [
    {
      "file_path": "file.py",
      "lines": [
        { "type": "add", "old_line": 0, "new_line": 10, "content": "+ new line" }
      ]
    }
  ]
}
```

#### Git 提交

**POST** `/api/tools/git/commit`

**请求体**
```json
{
  "repo_path": "/path/to/repo",
  "message": "feat: add new feature",
  "amend": false
}
```

**响应**
```json
{
  "success": true,
  "hash": "abc123"
}
```

## 3. gRPC API

gRPC 服务定义在 `shared/proto/` 目录

### 3.1 AgentService

```protobuf
service AgentService {
  rpc CreateSession(CreateSessionRequest) returns (CreateSessionResponse);
  rpc GetSession(GetSessionRequest) returns (GetSessionResponse);
  rpc ListSessions(ListSessionsRequest) returns (ListSessionsResponse);
  rpc DeleteSession(DeleteSessionRequest) returns (DeleteSessionResponse);
  rpc SendMessage(SendMessageRequest) returns (SendMessageResponse);
  rpc StreamMessages(StreamMessagesRequest) returns (stream Message);
  rpc CreateTask(CreateTaskRequest) returns (CreateTaskResponse);
  rpc GetTask(GetTaskRequest) returns (GetTaskResponse);
  rpc CancelTask(CancelTaskRequest) returns (CancelTaskResponse);
  rpc PauseTask(PauseTaskRequest) returns (PauseTaskResponse);
  rpc ResumeTask(ResumeTaskRequest) returns (ResumeTaskResponse);
  rpc GetAgentStatus(GetAgentStatusRequest) returns (GetAgentStatusResponse);
  rpc ListActiveAgents(ListActiveAgentsRequest) returns (ListActiveAgentsResponse);
}
```

### 3.2 ToolService

```protobuf
service ToolService {
  rpc FileRead(FileReadRequest) returns (FileReadResponse);
  rpc FileWrite(FileWriteRequest) returns (FileWriteResponse);
  rpc FileList(FileListRequest) returns (FileListResponse);
  rpc FileSearch(FileSearchRequest) returns (FileSearchResponse);
  rpc FileTree(FileTreeRequest) returns (FileTreeResponse);
  rpc ShellExecute(ShellExecuteRequest) returns (ShellExecuteResponse);
  rpc GitStatus(GitStatusRequest) returns (GitStatusResponse);
  rpc GitLog(GitLogRequest) returns (GitLogResponse);
  rpc GitDiff(GitDiffRequest) returns (GitDiffResponse);
  rpc GitCommit(GitCommitRequest) returns (GitCommitResponse);
  rpc TestRun(TestRunRequest) returns (TestRunResponse);
}
```

## 4. 错误响应

所有 API 错误响应格式：

```json
{
  "detail": "错误描述"
}
```

常见 HTTP 状态码：
- `200`: 成功
- `400`: 请求错误
- `404`: 资源不存在
- `500`: 服务器内部错误

## 5. 速率限制

暂无速率限制，但建议：
- 批量操作使用延迟
- 避免高频轮询
- 使用 WebSocket 替代轮询