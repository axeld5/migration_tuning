"""Unified setup script for Windows and Linux that installs all required tools."""
import os
import platform
import subprocess
import sys
import urllib.request
from pathlib import Path


def is_windows():
    """Check if running on Windows."""
    return platform.system() == "Windows"


def is_linux():
    """Check if running on Linux."""
    return platform.system() == "Linux"


def run_command(cmd, check=True, shell=False):
    """Run a command and return success status."""
    try:
        if isinstance(cmd, str):
            cmd = cmd.split() if not shell else cmd
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            shell=shell,
            timeout=300,
        )
        if check and result.returncode != 0:
            return False, result.stderr
        return True, result.stdout
    except FileNotFoundError:
        return False, "Command not found"
    except subprocess.TimeoutExpired:
        return False, "Command timed out"
    except Exception as e:
        return False, str(e)


def check_command(cmd, name):
    """Check if a command exists."""
    success, output = run_command([cmd, "--version"], check=False)
    if success:
        version = output.strip().split("\n")[0] if output else "installed"
        print(f"[OK] {name}: {version}")
        return True
    else:
        print(f"[MISSING] {name}")
        return False


def install_rust():
    """Install Rust toolchain."""
    print("\n=== Installing Rust ===")
    if is_windows():
        # Try chocolatey first
        choco_ok, _ = run_command("choco --version", check=False)
        if choco_ok:
            print("Installing Rust via Chocolatey...")
            success, output = run_command("choco install rust -y", shell=True)
            if success:
                print("[OK] Rust installed via Chocolatey")
                return True
        
        # Try winget
        winget_ok, _ = run_command("winget --version", check=False)
        if winget_ok:
            print("Installing Rust via winget...")
            success, output = run_command("winget install Rustlang.Rustup", shell=True)
            if success:
                print("[OK] Rust installed via winget")
                return True
        
        # Download rustup-init.exe
        rustup_url = "https://win.rustup.rs/x86_64"
        rustup_path = Path.home() / "rustup-init.exe"
        
        print("Downloading Rust installer...")
        try:
            urllib.request.urlretrieve(rustup_url, rustup_path)
            print("[OK] Rust installer downloaded")
            print(f"Please run: {rustup_path}")
            print("Or install via: https://www.rust-lang.org/tools/install")
            return False
        except Exception as e:
            print(f"[FAIL] Failed to download: {e}")
            print("Please install Rust manually from: https://www.rust-lang.org/tools/install")
            return False
    else:
        # Linux/Mac - use rustup script
        print("Installing Rust via rustup...")
        # Check if curl is available
        curl_ok, _ = run_command("curl --version", check=False)
        if not curl_ok:
            print("[FAIL] curl is required but not found")
            print("Install curl first, or download rustup manually")
            return False
        
        success, output = run_command(
            "curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y",
            shell=True,
        )
        if success:
            print("[OK] Rust installed successfully")
            print("Please run: source $HOME/.cargo/env")
            print("Or restart your terminal")
            return True
        else:
            print(f"[FAIL] Rust installation failed: {output}")
            return False


def install_nodejs_windows():
    """Install Node.js on Windows."""
    print("\n=== Installing Node.js (Windows) ===")
    
    # Try chocolatey first
    choco_ok, _ = run_command("choco --version", check=False)
    if choco_ok:
        print("Installing Node.js via Chocolatey (this may take a few minutes)...")
        success, output = run_command("choco install nodejs -y", shell=True)
        if success:
            print("[OK] Node.js installed via Chocolatey")
            print("Please restart your terminal for PATH changes to take effect")
            return True
        else:
            print(f"[WARN] Chocolatey install failed: {output}")
    
    # Try winget
    winget_ok, _ = run_command("winget --version", check=False)
    if winget_ok:
        print("Installing Node.js via winget (this may take a few minutes)...")
        success, output = run_command("winget install OpenJS.NodeJS --accept-package-agreements --accept-source-agreements", shell=True)
        if success:
            print("[OK] Node.js installed via winget")
            print("Please restart your terminal for PATH changes to take effect")
            return True
        else:
            print(f"[WARN] winget install failed: {output}")
    
    # Manual download instructions
    print("\n[INFO] Automatic installation failed or not available")
    print("Please install Node.js manually:")
    print("1. Download from: https://nodejs.org/")
    print("2. Or use Chocolatey: choco install nodejs")
    print("3. Or use winget: winget install OpenJS.NodeJS")
    return False


def install_nodejs_linux():
    """Install Node.js on Linux."""
    print("\n=== Installing Node.js (Linux) ===")
    
    # Try nvm first (recommended, but requires installation)
    nvm_script = Path.home() / ".nvm" / "nvm.sh"
    if nvm_script.exists():
        print("Installing Node.js via nvm...")
        success, output = run_command(
            "source ~/.nvm/nvm.sh && nvm install --lts && nvm use --lts",
            shell=True,
        )
        if success:
            print("[OK] Node.js installed via nvm")
            return True
    
    # Try package manager
    if os.path.exists("/usr/bin/apt-get"):
        print("Installing Node.js via apt (this may require sudo password)...")
        success, output = run_command("sudo apt-get update && sudo apt-get install -y nodejs npm", shell=True)
        if success:
            print("[OK] Node.js installed via apt")
            return True
        else:
            print(f"[WARN] apt install failed: {output}")
    elif os.path.exists("/usr/bin/yum"):
        print("Installing Node.js via yum (this may require sudo password)...")
        success, output = run_command("sudo yum install -y nodejs npm", shell=True)
        if success:
            print("[OK] Node.js installed via yum")
            return True
        else:
            print(f"[WARN] yum install failed: {output}")
    elif os.path.exists("/usr/bin/pacman"):
        print("Installing Node.js via pacman (this may require sudo password)...")
        success, output = run_command("sudo pacman -S --noconfirm nodejs npm", shell=True)
        if success:
            print("[OK] Node.js installed via pacman")
            return True
        else:
            print(f"[WARN] pacman install failed: {output}")
    
    print("\n[INFO] Automatic installation failed or requires manual setup")
    print("Options:")
    print("1. Install nvm first, then run this script again:")
    print("   curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash")
    print("2. Install via your package manager manually")
    return False


def install_cpp_windows():
    """Install C++ compiler on Windows."""
    print("\n=== Installing C++ Compiler (Windows) ===")
    
    # Try chocolatey for MinGW
    choco_ok, _ = run_command("choco --version", check=False)
    if choco_ok:
        print("Installing MinGW-w64 via Chocolatey (this may take a few minutes)...")
        success, output = run_command("choco install mingw -y", shell=True)
        if success:
            print("[OK] MinGW-w64 installed via Chocolatey")
            print("Please restart your terminal for PATH changes to take effect")
            return True
        else:
            print(f"[WARN] Chocolatey install failed: {output}")
    
    # Try winget
    winget_ok, _ = run_command("winget --version", check=False)
    if winget_ok:
        print("Installing MinGW-w64 via winget (this may take a few minutes)...")
        success, output = run_command("winget install mingw-w64", shell=True)
        if success:
            print("[OK] MinGW-w64 installed via winget")
            print("Please restart your terminal for PATH changes to take effect")
            return True
        else:
            print(f"[WARN] winget install failed: {output}")
    
    # Check if WSL is available
    wsl_ok, _ = run_command("wsl --status", check=False)
    if wsl_ok:
        print("\n[INFO] WSL detected. You can install g++ inside WSL:")
        print("  wsl")
        print("  sudo apt-get update")
        print("  sudo apt-get install g++")
    
    print("\n[INFO] Automatic installation failed or not available")
    print("Options:")
    print("1. Install MinGW-w64 manually: https://www.mingw-w64.org/downloads/")
    print("2. Use WSL (recommended): wsl --install")
    print("3. Use Chocolatey: choco install mingw")
    return False


def install_cpp_linux():
    """Install C++ compiler on Linux."""
    print("\n=== Installing C++ Compiler (Linux) ===")
    
    if os.path.exists("/usr/bin/apt-get"):
        print("Installing g++ via apt (this may require sudo password)...")
        success, output = run_command("sudo apt-get update && sudo apt-get install -y g++", shell=True)
        if success:
            print("[OK] g++ installed via apt")
            return True
        else:
            print(f"[WARN] apt install failed: {output}")
    elif os.path.exists("/usr/bin/yum"):
        print("Installing g++ via yum (this may require sudo password)...")
        success, output = run_command("sudo yum install -y gcc-c++", shell=True)
        if success:
            print("[OK] g++ installed via yum")
            return True
        else:
            print(f"[WARN] yum install failed: {output}")
    elif os.path.exists("/usr/bin/pacman"):
        print("Installing g++ via pacman (this may require sudo password)...")
        success, output = run_command("sudo pacman -S --noconfirm gcc", shell=True)
        if success:
            print("[OK] g++ installed via pacman")
            return True
        else:
            print(f"[WARN] pacman install failed: {output}")
    elif os.path.exists("/usr/bin/dnf"):
        print("Installing g++ via dnf (this may require sudo password)...")
        success, output = run_command("sudo dnf install -y gcc-c++", shell=True)
        if success:
            print("[OK] g++ installed via dnf")
            return True
        else:
            print(f"[WARN] dnf install failed: {output}")
    
    print("\n[INFO] Automatic installation failed or requires sudo")
    print("Please install g++ manually:")
    print("  sudo apt-get install g++  # Debian/Ubuntu")
    print("  sudo yum install gcc-c++  # RHEL/CentOS")
    print("  sudo pacman -S gcc       # Arch")
    return False


def install_catch2():
    """Download Catch2 header file."""
    print("\n=== Installing Catch2 ===")
    
    catch2_dir = Path("third_party") / "catch2"
    catch2_dir.mkdir(parents=True, exist_ok=True)
    catch2_file = catch2_dir / "catch.hpp"
    
    if catch2_file.exists():
        print("[OK] Catch2 already downloaded")
        return True
    
    catch2_url = "https://github.com/catchorg/Catch2/releases/download/v3.5.4/catch_amalgamated.hpp"
    
    print("Downloading Catch2 single header...")
    try:
        urllib.request.urlretrieve(catch2_url, catch2_file)
        print(f"[OK] Catch2 downloaded to {catch2_file}")
        return True
    except Exception as e:
        print(f"[FAIL] Failed to download Catch2: {e}")
        print("Please download manually from: https://github.com/catchorg/Catch2/releases")
        return False


def setup_uv():
    """Setup uv Python environment."""
    print("\n=== Setting up Python Environment ===")
    
    # Check if uv is installed
    uv_ok, _ = run_command("uv --version", check=False)
    if not uv_ok:
        print("Installing uv...")
        if is_windows():
            success, output = run_command(
                'powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"',
                shell=True,
            )
        else:
            success, output = run_command(
                "curl -LsSf https://astral.sh/uv/install.sh | sh",
                shell=True,
            )
        if not success:
            print(f"[WARN] uv installation may have failed: {output}")
            print("Please install uv manually: https://github.com/astral-sh/uv")
    
    # Sync dependencies
    print("Installing Python dependencies...")
    success, output = run_command("uv sync")
    if success:
        print("[OK] Python dependencies installed")
        return True
    else:
        print(f"[WARN] uv sync had issues: {output}")
        return False


def main():
    """Main setup function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Setup migration_tuning environment")
    parser.add_argument(
        "-y", "--yes",
        action="store_true",
        help="Automatically install missing tools without prompting"
    )
    parser.add_argument(
        "--skip-install",
        action="store_true",
        help="Skip installation, only check status"
    )
    args = parser.parse_args()
    
    print("=" * 60)
    print("Migration Tuning - Complete Environment Setup")
    print("=" * 60)
    print(f"Platform: {platform.system()} {platform.release()}")
    print()
    
    # Check current status
    print("=== Checking Current Installation ===")
    rust_ok = check_command("cargo", "Rust (cargo)")
    node_ok = check_command("node", "Node.js")
    # npm usually comes with Node.js, but check separately
    npm_ok, _ = run_command("npm --version", check=False)
    if npm_ok:
        npm_version, _ = run_command("npm --version", check=False)
        if npm_version:
            print(f"[OK] npm: {npm_version.strip()}")
        else:
            print("[OK] npm: installed (with Node.js)")
    else:
        if node_ok:
            print("[WARN] npm: not found (but Node.js is installed)")
        else:
            print("[MISSING] npm")
    cpp_ok = check_command("g++", "C++ (g++)")
    
    if is_windows():
        if not cpp_ok:
            # Check for MSVC cl
            cl_ok, _ = run_command("cl", check=False)
            if cl_ok:
                print("[OK] MSVC cl found (but g++ recommended)")
                cpp_ok = True
    
    print()
    
    if args.skip_install:
        print("Skipping installation (--skip-install flag)")
        return
    
    # Ask user if they want to install missing tools
    missing = []
    if not rust_ok:
        missing.append("Rust")
    if not node_ok:
        missing.append("Node.js")
    if not cpp_ok:
        missing.append("C++ compiler")
    
    if missing:
        print(f"Missing tools: {', '.join(missing)}")
        
        if args.yes:
            print("Auto-installing missing tools (-y flag)...")
            install_missing = True
        else:
            try:
                response = input("\nDo you want to install missing tools? (y/n): ").strip().lower()
                install_missing = response == 'y'
            except (EOFError, KeyboardInterrupt):
                print("\nNon-interactive mode detected. Use -y flag to auto-install.")
                print("Or use --skip-install to only check status.")
                install_missing = False
        
        if not install_missing:
            print("Skipping automatic installation.")
            print("Please install manually and run this script again.")
            return
        
        # Install missing tools
        if not rust_ok:
            install_rust()
        
        if not node_ok:
            if is_windows():
                install_nodejs_windows()
            else:
                install_nodejs_linux()
        
        if not cpp_ok:
            if is_windows():
                install_cpp_windows()
            else:
                install_cpp_linux()
    else:
        print("[OK] All language toolchains are installed!")
    
    # Always install Catch2
    install_catch2()
    
    # Setup Python environment
    setup_uv()
    
    # Final status check
    print("\n" + "=" * 60)
    print("Final Status Check")
    print("=" * 60)
    rust_final = check_command("cargo", "Rust (cargo)")
    node_final = check_command("node", "Node.js")
    cpp_final = check_command("g++", "C++ (g++)")
    if is_windows() and not cpp_final:
        cl_ok, _ = run_command("cl", check=False)
        if cl_ok:
            print("[OK] MSVC cl found (g++ recommended for compatibility)")
            cpp_final = True
    
    print()
    print("=" * 60)
    print("Setup Complete!")
    print("=" * 60)
    
    all_ready = rust_final and node_final and cpp_final
    
    if all_ready:
        print("\n[SUCCESS] All required tools are installed and ready!")
    else:
        print("\n[INFO] Some tools may need manual installation or terminal restart")
        if not rust_final and rust_ok:
            print("  - Rust: Restart terminal or run: source $HOME/.cargo/env")
        if not node_final and node_ok:
            print("  - Node.js: Restart terminal for PATH changes")
        if not cpp_final and cpp_ok:
            print("  - C++: Restart terminal or add to PATH manually")
    
    print("\nNext steps:")
    print("1. If any tools were just installed, restart your terminal")
    print("2. Verify installation:")
    print("   uv run python scripts/setup_environment.py")
    print("   # or")
    print("   python scripts/setup_environment.py")
    print("\n3. Start using the project:")
    print("   uv run python scripts/00_make_splits.py")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
