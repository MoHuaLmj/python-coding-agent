#!/bin/bash
# Proto generation script for coding-agent

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

PROTO_DIR="$PROJECT_ROOT/shared/proto"
BACKEND_GRPC_DIR="$PROJECT_ROOT/backend/src/coding_agent/grpc/generated"

echo "=== Proto Generation for Coding Agent ==="
echo "Proto dir: $PROTO_DIR"
echo "Output dir: $BACKEND_GRPC_DIR"

# Create output directory if it doesn't exist
mkdir -p "$BACKEND_GRPC_DIR"

# Check if protoc is installed
if ! command -v protoc &> /dev/null; then
    echo "Error: protoc is not installed"
    echo "Install with: apt install protobuf-compiler (Ubuntu) or brew install protobuf (macOS)"
    exit 1
fi

# Install grpc-tools Python package if not available
python -c "import grpc_tools" 2>/dev/null || pip install grpcio-tools

# Generate Python gRPC code
echo "Generating Python gRPC code..."

protoc \
    --proto_path="$PROTO_DIR" \
    --python_out="$BACKEND_GRPC_DIR" \
    --grpc_python_out="$BACKEND_GRPC_DIR" \
    "$PROTO_DIR/agent.proto"

protoc \
    --proto_path="$PROTO_DIR" \
    --python_out="$BACKEND_GRPC_DIR" \
    --grpc_python_out="$BACKEND_GRPC_DIR" \
    "$PROTO_DIR/tool.proto"

# Fix imports in generated files (grpc_tools generates wrong import paths)
cd "$BACKEND_GRPC_DIR"
for file in *.py; do
    if [ -f "$file" ]; then
        # Replace relative imports with proper package imports
        sed -i 's/import agent_pb2/from coding_agent.grpc.generated import agent_pb2/' "$file" 2>/dev/null || true
        sed -i 's/import tool_pb2/from coding_agent.grpc.generated import tool_pb2/' "$file" 2>/dev/null || true
    fi
done

echo "=== Proto generation complete ==="
ls -la "$BACKEND_GRPC_DIR"