# Quick Setup Guide

## 🚀 One-Command Setup

Run the unified setup script:

```bash
# Windows
python scripts/setup_all.py

# Linux/Mac  
python3 scripts/setup_all.py
```

The script will:
- ✅ Check for Rust, Node.js, and C++ compiler
- ✅ Automatically install missing tools (where possible)
- ✅ Download Catch2 testing framework
- ✅ Set up Python environment with uv

### Command-Line Options

```bash
# Auto-install without prompts
python scripts/setup_all.py -y

# Check status only (no installation)
python scripts/setup_all.py --skip-install
```

## ✅ Current Status

After running the setup script, you'll see which tools are installed:

- ✅ **Python/uv**: Ready (installed automatically)
- ✅ **Node.js**: Installed (v22.7.0) — JavaScript tests ready
- ⚠️ **Rust**: Needs installation
- ⚠️ **C++ (g++)**: Needs installation (or use WSL)
- ⚠️ **Catch2**: Will be downloaded automatically

## 📋 Manual Installation (if needed)

### Rust
```bash
# Windows: Download installer or use Chocolatey
choco install rust
# Or: https://www.rust-lang.org/tools/install

# Linux/Mac
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

### C++ Compiler

**Windows Options:**
1. **MinGW-w64** (via Chocolatey): `choco install mingw`
2. **WSL** (recommended): `wsl --install`, then `sudo apt-get install g++`

**Linux:**
```bash
sudo apt-get install g++  # Debian/Ubuntu
sudo yum install gcc-c++   # RHEL/CentOS
sudo pacman -S gcc        # Arch
```

### Catch2
Automatically downloaded by the setup script, or manually:
```bash
python scripts/install_catch2.py
```

## 🧪 Verify Installation

```bash
# Check all tools
uv run python scripts/setup_environment.py

# Or activate environment and run
uv shell
python scripts/setup_environment.py
```

## 🚀 Usage

### Activate Environment
```bash
# Option 1: Use uv run (recommended)
uv run python scripts/00_make_splits.py

# Option 2: Activate shell
uv shell
python scripts/00_make_splits.py
```

### Run Test Runners
```python
from runners import run_js_test, run_cpp_test, run_rust_test

# Example: Test JavaScript solution
result = run_js_test(
    test_id=511,
    solution_code="function find_Min_Sum(num) { ... }"
)
print(result)
```

## 📝 Notes

- Python environment is managed by `uv` and stored in `.venv/`
- All Python dependencies are in `pyproject.toml`
- Test files are generated in `gen/tests/`
- Solutions should be placed in `gen/solutions/{lang}/`
- After installing new tools, restart your terminal for PATH changes
