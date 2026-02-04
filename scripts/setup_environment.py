"""Setup script to verify and install required tools for test runners."""
import subprocess
import sys
from pathlib import Path


def check_command(cmd: str, name: str, install_url: str) -> bool:
    """Check if a command is available."""
    try:
        result = subprocess.run(
            [cmd, "--version"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if result.returncode == 0:
            version = result.stdout.strip().split("\n")[0]
            print(f"[OK] {name} found: {version}")
            return True
        else:
            print(f"[FAIL] {name} not found")
            return False
    except FileNotFoundError:
        print(f"[FAIL] {name} not found")
        return False
    except Exception as e:
        print(f"[ERROR] Error checking {name}: {e}")
        return False


def check_nodejs() -> bool:
    """Check Node.js and npm."""
    node_ok = check_command("node", "Node.js", "https://nodejs.org/")
    # npm usually comes with Node.js, but check separately
    try:
        npm_result = subprocess.run(
            ["npm", "--version"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if npm_result.returncode == 0:
            print(f"[OK] npm found: {npm_result.stdout.strip()}")
            npm_ok = True
        else:
            print(f"[WARN] npm not found (but Node.js is installed)")
            npm_ok = False
    except:
        print(f"[WARN] npm not found (but Node.js is installed)")
        npm_ok = False
    return node_ok  # npm is optional if we can install packages manually


def check_rust() -> bool:
    """Check Rust toolchain."""
    rustc_ok = check_command("rustc", "rustc", "https://www.rust-lang.org/")
    cargo_ok = check_command("cargo", "cargo", "https://www.rust-lang.org/")
    return rustc_ok and cargo_ok


def check_cpp() -> bool:
    """Check C++ compiler."""
    # Try g++ first (Linux/Mac/Git Bash)
    gpp_ok = check_command("g++", "g++", "https://gcc.gnu.org/")
    if gpp_ok:
        return True
    
    # Try cl (MSVC on Windows)
    cl_ok = check_command("cl", "MSVC cl", "https://visualstudio.microsoft.com/")
    if cl_ok:
        print("⚠ MSVC detected. Note: C++ runner currently expects g++/Catch2.")
        print("  You may need to install MinGW-w64 or use WSL for C++ tests.")
        return True
    
    return False


def check_catch2() -> bool:
    """Check if Catch2 headers are available."""
    # Check common locations
    common_paths = [
        Path("/usr/include/catch2"),
        Path("/usr/local/include/catch2"),
        Path("C:/vcpkg/installed/x64-windows/include/catch2"),
    ]
    
    for path in common_paths:
        if path.exists():
            print(f"[OK] Catch2 found at {path}")
            return True
    
    print("[WARN] Catch2 not found in common locations.")
    print("  Install Catch2: https://github.com/catchorg/Catch2")
    print("  Or download single header: https://github.com/catchorg/Catch2/releases")
    return False


def main():
    """Check all required tools."""
    print("Checking environment setup...\n")
    
    all_ok = True
    
    print("=== Python Environment ===")
    print(f"Python: {sys.version}")
    print()
    
    print("=== JavaScript/Node.js ===")
    js_ok = check_nodejs()
    if not js_ok:
        print("  Install: https://nodejs.org/")
    print()
    all_ok = all_ok and js_ok
    
    print("=== Rust ===")
    rust_ok = check_rust()
    if not rust_ok:
        print("  Install: https://www.rust-lang.org/tools/install")
        print("  Run: curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh")
    print()
    all_ok = all_ok and rust_ok
    
    print("=== C++ ===")
    cpp_ok = check_cpp()
    if not cpp_ok:
        print("  Install g++:")
        print("    - Linux: sudo apt-get install g++")
        print("    - Mac: xcode-select --install")
        print("    - Windows: Install MinGW-w64 or use WSL")
    print()
    all_ok = all_ok and cpp_ok
    
    print("=== Catch2 (C++ Testing Framework) ===")
    catch2_ok = check_catch2()
    print()
    
    print("=" * 50)
    if all_ok:
        print("[SUCCESS] All core tools are installed!")
        if not catch2_ok:
            print("[WARN] Note: Catch2 may need to be installed separately for C++ tests.")
        print("\nYou can now run the test runners.")
    else:
        print("[FAIL] Some tools are missing. Please install them before running tests.")
        sys.exit(1)


if __name__ == "__main__":
    main()
