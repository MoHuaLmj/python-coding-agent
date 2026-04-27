# Coding Agent 项目规范

## 项目概述

Coding Agent 是一个类似 Codex 的桌面应用，使用 LangChain/LangGraph 构建多 Agent 协作系统，能够自动化完成编程任务。

- **前端**: Electron + React + Ant Design + Monaco Editor
- **后端**: Python FastAPI + gRPC
- **Agent**: 基于 LangGraph 的星型拓扑多 Agent 架构
- **LLM**: OpenAI 兼容接口 (DeepSeek V4 Pro)
- **存储**: Redis + 文件系统

## 技术栈版本约束

### 前端 (Node.js 20.x, Electron 28.x)

```
node >= 20.0.0
electron >= 28.0.0 (稳定版)
react >= 18.2.0
antd >= 5.12.0
typescript >= 5.3.0
vite >= 5.0.0
@monaco-editor/react >= 4.6.0
@grpc/grpc-js >= 1.10.0
zustand >= 4.5.0 (状态管理)
```

### 后端 (Python 3.11+)

```
python >= 3.11
fastapi >= 0.110.0
uvicorn[standard] >= 0.27.0
grpcio >= 1.62.0
grpcio-tools >= 1.62.0
langchain >= 0.1.0
langgraph >= 0.0.20
openai >= 1.30.0
redis >= 5.0.0
pydantic >= 2.6.0
gitpython >= 3.1.0
sh >= 2.0.0
pytest >= 8.0.0
```

## 开发规则

### 1. TDD 驱动

- 所有功能开发遵循 Test-Driven Development
- 先写测试，再写实现
- 测试覆盖率目标: 核心模块 80%+
- 测试文件位于 `backend/tests/` 和 `frontend/src/__tests__/`

### 2. Git Worktree 隔离

- 所有功能开发在独立的 git worktree 中进行
- 创建 worktree: `git worktree add -b feature/xxx ../feature-xxx`
- 测试通过后才合并到主分支
- 禁止在 main/master 分支直接开发

### 3. Code Review

- 代码必须经过 review 才能 commit
- 使用 pr-review-toolkit:review-pr 进行 review
- Review 通过后自行合并

### 4. Karpathy 原则

- 遵循 andrej-karpathy-skills:karpathy-guidelines 的规范
- 避免过度工程化
- 保持代码简洁、可读
- 优先考虑正确性，再考虑优化

## 文档结构

```
docs/
├── architecture/     # 架构文档
│   ├── README.md
│   ├── agent-design.md
│   ├── grpc-api.md
│   └── data-model.md
├── api/              # 接口文档
└── design/          # 设计文档
    └── specs/       # 已批准的 spec
```

## 项目目录结构

```
python-coding-agent/
├── frontend/
│   ├── electron/         # Electron 主进程
│   ├── src/
│   │   ├── components/   # React 组件
│   │   ├── hooks/        # 自定义 Hooks
│   │   ├── store/        # 状态管理
│   │   ├── services/     # gRPC 客户端
│   │   └── __tests__/    # 前端测试
│   └── package.json
├── backend/
│   ├── src/coding_agent/
│   │   ├── api/          # FastAPI 路由
│   │   ├── grpc/         # gRPC 服务
│   │   ├── agent/        # Agent 核心 (LangGraph)
│   │   ├── tools/        # 工具实现
│   │   ├── llm/          # LLM 接口
│   │   └── memory/       # 记忆系统
│   ├── tests/            # 后端测试
│   └── pyproject.toml
├── shared/proto/         # 共享 Proto 定义
└── scripts/              # 构建脚本
```

## 开发流程

1. **规划**: 使用 brainstorming skill 讨论需求
2. **设计**: 编写 design doc 并获得批准
3. **实现**: 在 worktree 中 TDD 开发
4. **Review**: 代码审查
5. **合并**: 测试通过后合并

## 关键文件

- `backend/src/coding_agent/agent/commander.py` - Commander Agent 核心
- `backend/src/coding_agent/grpc/servicers/agent.py` - gRPC 服务
- `shared/proto/agent.proto` - Agent 服务定义
- `shared/proto/tool.proto` - 工具服务定义

## 环境变量

后端需要配置:
```
DEEPSEEK_API_KEY=xxx
DEEPSEEK_API_BASE=https://api.deepseek.com
REDIS_URL=redis://localhost:6379
GRPC_PORT=50051
```