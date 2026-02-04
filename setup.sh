#!/bin/bash
# Setup script for Linux/Mac

set -e

echo "Setting up migration_tuning environment..."

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "Installing uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.cargo/bin:$PATH"
fi

# Install Python dependencies
echo "Installing Python dependencies..."
uv sync

# Check Node.js
if ! command -v node &> /dev/null; then
    echo "Node.js not found. Please install from https://nodejs.org/"
else
    echo "Node.js found: $(node --version)"
fi

# Check Rust
if ! command -v cargo &> /dev/null; then
    echo "Rust not found. Installing..."
    curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
    source "$HOME/.cargo/env"
else
    echo "Rust found: $(cargo --version)"
fi

# Check C++ compiler
if ! command -v g++ &> /dev/null; then
    echo "g++ not found. Install with: sudo apt-get install g++ (Linux) or xcode-select --install (Mac)"
else
    echo "g++ found: $(g++ --version | head -n 1)"
fi

# Download Catch2 if not present
if [ ! -f "third_party/catch2/catch.hpp" ]; then
    echo "Downloading Catch2..."
    python scripts/install_catch2.py
fi

echo ""
echo "Setup complete! Run 'uv run python scripts/setup_environment.py' to verify."
