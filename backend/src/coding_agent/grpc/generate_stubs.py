"""Generate gRPC Python stubs from proto files at runtime."""

import os
import sys
from pathlib import Path

try:
    from grpc_tools import protoc
except ImportError:
    print("Installing grpcio-tools...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "grpcio-tools"])
    from grpc_tools import protoc

PROTO_DIR = Path("/mnt/d/Study/Project/claude_learn/python-coding-agent/shared/proto")
OUT_DIR = Path(__file__).parent


def generate_proto_files():
    """Generate Python gRPC stubs from proto files."""
    proto_files = ["agent.proto", "tool.proto"]

    original_cwd = os.getcwd()
    try:
        os.chdir(PROTO_DIR)
        for proto_file in proto_files:
            result = protoc.main([
                f"-I{PROTO_DIR}",
                f"--python_out={OUT_DIR}",
                f"--grpc_python_out={OUT_DIR}",
                f"./{proto_file}",
            ])
            if result != 0:
                print(f"Failed to generate {proto_file}")
                sys.exit(1)
            print(f"Generated {proto_file}")
    finally:
        os.chdir(original_cwd)

    # Fix imports in generated files
    for f in OUT_DIR.glob("*_pb2*.py"):
        content = f.read_text()
        content = content.replace(
            "import agent_pb2",
            "from coding_agent.grpc.generated import agent_pb2"
        )
        content = content.replace(
            "import tool_pb2",
            "from coding_agent.grpc.generated import tool_pb2"
        )
        content = content.replace(
            "from agent_pb2 import",
            "from coding_agent.grpc.generated.agent_pb2 import"
        )
        content = content.replace(
            "from tool_pb2 import",
            "from coding_agent.grpc.generated.tool_pb2 import"
        )
        f.write_text(content)
        print(f"Fixed imports in {f.name}")

    print("Proto generation complete!")


if __name__ == "__main__":
    generate_proto_files()