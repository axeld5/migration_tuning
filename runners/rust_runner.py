"""Rust test runner using cargo."""
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, Optional


def run_rust_test(
    test_id: int,
    solution_code: str,
    test_file_path: Optional[Path] = None,
    timeout: int = 10,
    base_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Run Rust tests for a given problem ID.
    
    Args:
        test_id: Problem ID
        solution_code: Rust solution code
        test_file_path: Path to test file (if None, will look in gen/tests/rust/)
        timeout: Timeout in seconds
        base_dir: Base directory for test files (defaults to current directory)
    
    Returns:
        Dictionary with status, passed_tests, total_tests, stderr, stdout
    """
    if base_dir is None:
        base_dir = Path(".")
    
    # Find test file if not provided
    if test_file_path is None:
        test_file_path = base_dir / "gen" / "tests" / "rust" / f"{test_id}.test.rs"
    
    if not test_file_path.exists():
        return {
            "status": "compile_error",
            "passed_tests": 0,
            "total_tests": 0,
            "stderr": f"Test file not found: {test_file_path}",
            "stdout": "",
        }
    
    # Create temporary directory for Cargo project
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        
        # Create Cargo.toml
        cargo_toml = """
[package]
name = "test-runner"
version = "0.1.0"
edition = "2021"

[[bin]]
name = "test-runner"
path = "src/main.rs"
"""
        (temp_path / "Cargo.toml").write_text(cargo_toml, encoding="utf-8")
        
        # Create src directory
        src_path = temp_path / "src"
        src_path.mkdir()
        
        # Write solution code (extract function, wrap in mod if needed)
        solution_content = solution_code
        if not solution_content.strip().startswith("pub fn") and "fn " in solution_content:
            # Make functions public if they're not already
            solution_content = re.sub(r'\bfn\s+(\w+)', r'pub fn \1', solution_content)
        
        # Write solution as lib.rs
        lib_path = src_path / "lib.rs"
        lib_path.write_text(solution_content, encoding="utf-8")
        
        # Read test file and append to lib.rs
        test_content = test_file_path.read_text(encoding="utf-8")
        # Remove the mod tests wrapper if present, we'll add it properly
        test_content = re.sub(r'#\[cfg\(test\)\]\s*mod\s+tests\s*\{', '', test_content)
        test_content = re.sub(r'^\s*use\s+super::\*;\s*\n', '', test_content, flags=re.MULTILINE)
        test_content = test_content.strip()
        if test_content.endswith('}'):
            test_content = test_content[:-1].strip()
        
        # Append tests to lib.rs
        lib_content = lib_path.read_text(encoding="utf-8")
        lib_content += "\n\n#[cfg(test)]\nmod tests {\n    use super::*;\n\n" + test_content + "\n}\n"
        lib_path.write_text(lib_content, encoding="utf-8")
        
        # Create a simple main.rs
        main_content = """
fn main() {
    // Tests are run via cargo test
}
"""
        (src_path / "main.rs").write_text(main_content, encoding="utf-8")
        
        try:
            # Run cargo test
            test_result = subprocess.run(
                ["cargo", "test", "--lib", "--", "--nocapture"],
                cwd=temp_path,
                capture_output=True,
                text=True,
                timeout=timeout,
            )
            
            stdout = test_result.stdout
            stderr = test_result.stderr
            
            # Parse cargo test output
            status, passed, total = _parse_cargo_test_output(stdout, stderr, test_result.returncode)
            
            return {
                "status": status,
                "passed_tests": passed,
                "total_tests": total,
                "stderr": stderr,
                "stdout": stdout,
            }
            
        except subprocess.TimeoutExpired:
            return {
                "status": "timeout",
                "passed_tests": 0,
                "total_tests": 0,
                "stderr": f"Test execution timed out after {timeout} seconds",
                "stdout": "",
            }
        except FileNotFoundError:
            return {
                "status": "compile_error",
                "passed_tests": 0,
                "total_tests": 0,
                "stderr": "cargo not found. Please install Rust toolchain.",
                "stdout": "",
            }
        except Exception as e:
            return {
                "status": "runtime_error",
                "passed_tests": 0,
                "total_tests": 0,
                "stderr": str(e),
                "stdout": "",
            }


def _parse_cargo_test_output(stdout: str, stderr: str, return_code: int) -> tuple:
    """Parse cargo test output to extract status and test counts."""
    # Cargo test format: "test result: ok. X passed; Y failed; Z total"
    result_match = re.search(r"test result:.*?(\d+)\s+passed.*?(\d+)\s+failed.*?(\d+)\s+total", stdout)
    
    if result_match:
        passed = int(result_match.group(1))
        failed = int(result_match.group(2))
        total = int(result_match.group(3))
        
        if return_code == 0 and failed == 0:
            status = "pass"
        elif passed > 0:
            status = "wrong_answer"
        else:
            status = "wrong_answer"
        
        return (status, passed, total)
    
    # Check for compilation errors
    if "error[" in stderr.lower() or "error:" in stderr.lower():
        if "cannot find" in stderr.lower() or "unresolved" in stderr.lower():
            return ("compile_error", 0, 0)
        return ("compile_error", 0, 0)
    
    # Fallback: count test functions
    test_functions = len(re.findall(r'#\[test\]', stdout))
    if test_functions > 0:
        if return_code == 0:
            return ("pass", test_functions, test_functions)
        else:
            return ("wrong_answer", 0, test_functions)
    
    if return_code != 0:
        return ("runtime_error", 0, 0)
    
    return ("runtime_error", 0, 0)
