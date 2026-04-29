"""gRPC Server startup script."""

import asyncio
import signal
import sys
from concurrent import futures
from typing import Optional

import grpc
from grpc import aio as grpc_aio

from coding_agent.grpc.generated import (
    agent_pb2_grpc,
    tool_pb2_grpc,
)
from coding_agent.grpc.servicers import AgentService, ToolService
from coding_agent.storage.memory_store import MemoryStore


# Global server reference for graceful shutdown
_server: Optional[grpc_aio.Server] = None


async def serve(
    host: str = "0.0.0.0",
    port: int = 50051,
    max_workers: int = 10,
    max_concurrent_rpcs: Optional[int] = None,
) -> grpc_aio.Server:
    """Start the gRPC server with all services.

    Args:
        host: Server bind address
        port: Server bind port
        max_workers: Thread pool size for sync handlers
        max_concurrent_rpcs: Limit concurrent RPCs

    Returns:
        The running gRPC server instance
    """
    global _server

    # Create server with options
    server = grpc_aio.server(
        futures.ThreadPoolExecutor(max_workers=max_workers),
        options=[
            ("grpc.max_send_message_length", 50 * 1024 * 1024),  # 50MB
            ("grpc.max_receive_message_length", 50 * 1024 * 1024),  # 50MB
        ],
    )

    if max_concurrent_rpcs:
        server.flags["grpc.max_concurrent_rpcs"] = max_concurrent_rpcs

    # Create service instances with shared store
    memory_store = MemoryStore()

    # Add services to server
    agent_pb2_grpc.add_AgentServiceServicer_to_server(
        AgentService(store=memory_store),
        server,
    )
    tool_pb2_grpc.add_ToolServiceServicer_to_server(
        ToolService(),
        server,
    )

    # Bind to address
    listen_addr = f"{host}:{port}"
    server.add_insecure_port(listen_addr)

    # Start server
    print(f"Starting gRPC server on {listen_addr}")
    await server.start()

    # Print registered services
    print("Registered services:")
    for service in serverlazily_get_all_service_names(server):
        print(f"  - {service}")

    _server = server
    return server


def serverlazily_get_all_service_names(server: grpc_aio.Server) -> list:
    """Get all registered service names."""
    # Get all service names from the server's method handlers
    # This is a workaround as gRPC doesn't expose service listing directly
    try:
        # For known services
        return [
            "coding_agent.AgentService",
            "coding_agent.ToolService",
        ]
    except Exception:
        return []


async def serve_with_reflection(
    host: str = "0.0.0.0",
    port: int = 50051,
) -> grpc_aio.Server:
    """Start gRPC server with reflection for easier debugging.

    Requires grpcio-reflection package.
    """
    try:
        from grpc_reflection.v1alpha import reflection
        from grpc_reflection.v1alpha.reflection import ServerReflection

        server = grpc_aio.server()

        # Get service names
        SERVICE_NAMES = (
            agent_pb2_grpc.DESCRIPTOR.services_by_name["AgentService"].full_name,
            tool_pb2_grpc.DESCRIPTOR.services_by_name["ToolService"].full_name,
        )

        # Add reflection service
        reflection.enable_server_reflection(SERVICE_NAMES, server)

        # Add services
        memory_store = MemoryStore()
        agent_pb2_grpc.add_AgentServiceServicer_to_server(
            AgentService(store=memory_store),
            server,
        )
        tool_pb2_grpc.add_ToolServiceServicer_to_server(
            ToolService(),
            server,
        )

        listen_addr = f"{host}:{port}"
        server.add_insecure_port(listen_addr)

        print(f"Starting gRPC server with reflection on {listen_addr}")
        await server.start()

        return server
    except ImportError:
        print("grpcio-reflection not installed, using basic server")
        return await serve(host, port)


async def wait_for_termination():
    """Wait for shutdown signal."""
    global _server
    if _server is None:
        return

    print("gRPC server running. Press Ctrl+C to stop.")
    try:
        await _server.wait_for_termination()
    except KeyboardInterrupt:
        print("\nShutting down gRPC server...")
        await _server.stop(grace=5)


async def shutdown_server():
    """Gracefully shutdown the server."""
    global _server
    if _server is not None:
        print("Stopping gRPC server...")
        await _server.stop(grace=5)
        _server = None


def setup_signal_handlers(loop: asyncio.AbstractEventLoop):
    """Setup signal handlers for graceful shutdown."""
    def signal_handler():
        print("\nReceived shutdown signal...")
        asyncio.create_task(shutdown_server())
        loop.stop()

    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, signal_handler)


async def async_main(host: str = "0.0.0.0", port: int = 50051, use_reflection: bool = False):
    """Async main entry point."""
    if use_reflection:
        server = await serve_with_reflection(host, port)
    else:
        server = await serve(host, port)

    try:
        await server.wait_for_termination()
    except KeyboardInterrupt:
        print("\nShutting down...")
        await server.stop(grace=5)


def main():
    """Main entry point for the gRPC server."""
    import argparse

    parser = argparse.ArgumentParser(description="Coding Agent gRPC Server")
    parser.add_argument("--host", default="0.0.0.0", help="Server bind host")
    parser.add_argument("--port", type=int, default=50051, help="Server bind port")
    parser.add_argument(
        "--reflection",
        action="store_true",
        help="Enable gRPC reflection for debugging",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=10,
        help="Thread pool max workers",
    )

    args = parser.parse_args()

    print("=" * 50)
    print("Coding Agent gRPC Server")
    print("=" * 50)
    print(f"Host: {args.host}")
    print(f"Port: {args.port}")
    print(f"Reflection: {'enabled' if args.reflection else 'disabled'}")
    print("=" * 50)

    try:
        asyncio.run(async_main(args.host, args.port, args.reflection))
    except KeyboardInterrupt:
        print("\nServer stopped.")
        sys.exit(0)


if __name__ == "__main__":
    main()