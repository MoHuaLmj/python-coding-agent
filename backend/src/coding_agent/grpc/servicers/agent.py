"""gRPC Agent service implementation."""

import uuid
from datetime import datetime
from typing import Dict, Optional

import grpc

from coding_agent.grpc.generated import (
    agent_pb2,
    agent_pb2_grpc,
    tool_pb2,
    tool_pb2_grpc,
)
from coding_agent.agent.base import AgentStatus, AgentType
from coding_agent.storage.memory_store import MemoryStore


class AgentService(agent_pb2_grpc.AgentServiceServicer):
    """gRPC service for agent operations."""

    def __init__(self, store: Optional[MemoryStore] = None):
        self.store = store or MemoryStore()
        self._sessions: Dict[str, agent_pb2.Session] = {}
        self._agents: Dict[str, agent_pb2.AgentStatus] = {}

    def CreateSession(
        self, request: agent_pb2.CreateSessionRequest, context: grpc.ServicerContext
    ) -> agent_pb2.CreateSessionResponse:
        """Create a new coding session."""
        session_id = str(uuid.uuid4())
        now = datetime.utcnow().isoformat()

        session = agent_pb2.Session(
            id=session_id,
            project_path=request.project_path,
            created_at=now,
            updated_at=now,
            state=agent_pb2.SessionState(
                variables={},
                active_agents=[],
            ),
            messages=[],
            tasks=[],
        )

        self._sessions[session_id] = session

        return agent_pb2.CreateSessionResponse(
            session_id=session_id,
            session=session,
        )

    def GetSession(
        self, request: agent_pb2.GetSessionRequest, context: grpc.ServicerContext
    ) -> agent_pb2.GetSessionResponse:
        """Get session by ID."""
        session = self._sessions.get(request.session_id)
        if not session:
            context.abort(grpc.StatusCode.NOT_FOUND, f"Session {request.session_id} not found")
        return agent_pb2.GetSessionResponse(session=session)

    def ListSessions(
        self, request: agent_pb2.ListSessionsRequest, context: grpc.ServicerContext
    ) -> agent_pb2.ListSessionsResponse:
        """List all sessions."""
        sessions = list(self._sessions.values())
        return agent_pb2.ListSessionsResponse(
            sessions=sessions,
            total=len(sessions),
        )

    def DeleteSession(
        self, request: agent_pb2.DeleteSessionRequest, context: grpc.ServicerContext
    ) -> agent_pb2.DeleteSessionResponse:
        """Delete a session."""
        if request.session_id in self._sessions:
            del self._sessions[request.session_id]
        return agent_pb2.DeleteSessionResponse(success=True)

    def SendMessage(
        self, request: agent_pb2.SendMessageRequest, context: grpc.ServicerContext
    ) -> agent_pb2.SendMessageResponse:
        """Send a message to a session."""
        session = self._sessions.get(request.session_id)
        if not session:
            context.abort(grpc.StatusCode.NOT_FOUND, f"Session {request.session_id} not found")

        message_id = str(uuid.uuid4())
        message = agent_pb2.Message(
            id=message_id,
            role="user",
            content=request.content,
            timestamp=int(datetime.utcnow().timestamp() * 1000),
        )

        session.messages.append(message)
        session.updated_at = datetime.utcnow().isoformat()

        return agent_pb2.SendMessageResponse(
            message_id=message_id,
            needs_confirmation=False,
            confirmations=[],
        )

    def StreamMessages(
        self, request: agent_pb2.StreamMessagesRequest, context: grpc.ServicerContext
    ):
        """Stream messages from a session (bidirectional streaming)."""
        session = self._sessions.get(request.session_id)
        if not session:
            context.abort(grpc.StatusCode.NOT_FOUND, f"Session {request.session_id} not found")

        # Send existing messages
        for msg in session.messages:
            yield msg

    def CreateTask(
        self, request: agent_pb2.CreateTaskRequest, context: grpc.ServicerContext
    ) -> agent_pb2.CreateTaskResponse:
        """Create a new task."""
        task_id = str(uuid.uuid4())

        task = agent_pb2.Task(
            id=task_id,
            type=request.type,
            status="pending",
            description=request.description,
            steps=[],
            current_step=0,
        )

        return agent_pb2.CreateTaskResponse(
            task_id=task_id,
            task=task,
        )

    def GetTask(
        self, request: agent_pb2.GetTaskRequest, context: grpc.ServicerContext
    ) -> agent_pb2.GetTaskResponse:
        """Get task by ID."""
        # TODO: Implement task storage and retrieval
        context.abort(grpc.StatusCode.NOT_FOUND, f"Task {request.task_id} not found")

    def CancelTask(
        self, request: agent_pb2.CancelTaskRequest, context: grpc.ServicerContext
    ) -> agent_pb2.CancelTaskResponse:
        """Cancel a task."""
        # TODO: Implement task cancellation
        return agent_pb2.CancelTaskResponse(success=False)

    def PauseTask(
        self, request: agent_pb2.PauseTaskRequest, context: grpc.ServicerContext
    ) -> agent_pb2.PauseTaskResponse:
        """Pause a task."""
        return agent_pb2.PauseTaskResponse(success=False)

    def ResumeTask(
        self, request: agent_pb2.ResumeTaskRequest, context: grpc.ServicerContext
    ) -> agent_pb2.ResumeTaskResponse:
        """Resume a paused task."""
        return agent_pb2.ResumeTaskResponse(success=False)

    def GetAgentStatus(
        self, request: agent_pb2.GetAgentStatusRequest, context: grpc.ServicerContext
    ) -> agent_pb2.GetAgentStatusResponse:
        """Get status of a specific agent type."""
        agent_type = request.agent_type or "commander"
        agent = self._agents.get(agent_type)

        if not agent:
            agent = agent_pb2.AgentStatus(
                type=agent_type,
                status="idle",
                session_id="",
                current_task_id="",
            )

        return agent_pb2.GetAgentStatusResponse(
            agent_type=agent.type,
            status=agent.status,
            current_task_id=agent.current_task_id,
        )

    def ListActiveAgents(
        self, request: agent_pb2.ListActiveAgentsRequest, context: grpc.ServicerContext
    ) -> agent_pb2.ListActiveAgentsResponse:
        """List all active agents."""
        return agent_pb2.ListActiveAgentsResponse(
            agents=list(self._agents.values()),
        )