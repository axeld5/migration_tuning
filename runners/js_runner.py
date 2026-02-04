"""JavaScript test runner using Node.js and Jest."""
import json
import platform
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, Optional


def is_windows():
    """Check if running on Windows."""
    return platform.system() == "Windows"


def run_js_test(
    test_id: int,
    solution_code: str,
    test_file_path: Optional[Path] = None,
    timeout: int = 10,
    base_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Run JavaScript tests for a given problem ID.
    
    Args:
        test_id: Problem ID
        solution_code: JavaScript solution code
        test_file_path: Path to test file (if None, will look in gen/tests/js/)
        timeout: Timeout in seconds
        base_dir: Base directory for test files (defaults to current directory)
    
    Returns:
        Dictionary with status, passed_tests, total_tests, stderr, stdout
    """
    if base_dir is None:
        base_dir = Path(".")
    
    # Find test file if not provided
    if test_file_path is None:
        test_file_path = base_dir / "gen" / "tests" / "js" / f"{test_id}.test.js"
    
    if not test_file_path.exists():
        return {
            "status": "compile_error",
            "passed_tests": 0,
            "total_tests": 0,
            "stderr": f"Test file not found: {test_file_path}",
            "stdout": "",
        }
    
    # Create temporary directory for solution file
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        
        # Write solution file
        solution_path = temp_path / "solution.js"
        solution_path.write_text(solution_code, encoding="utf-8")
        
        # Copy test file to temp directory
        test_content = test_file_path.read_text(encoding="utf-8")
        test_path = temp_path / "test.js"
        test_path.write_text(test_content, encoding="utf-8")
        
        # Create package.json for Jest
        package_json = {
            "name": "test-runner",
            "version": "1.0.0",
            "scripts": {
                "test": "jest test.js --no-coverage"
            },
            "devDependencies": {
                "jest": "^29.0.0"
            }
        }
        (temp_path / "package.json").write_text(json.dumps(package_json), encoding="utf-8")
        
        # Install Jest (quick check if node_modules exists, otherwise install)
        try:
            # Use shell=True on Windows to find npm in PATH
            install_cmd = "npm install" if is_windows() else ["npm", "install"]
            subprocess.run(
                install_cmd,
                cwd=temp_path,
                capture_output=True,
                timeout=60,  # Increased timeout for npm install
                check=False,
                shell=is_windows(),
            )
        except Exception as e:
            print(f"Warning: npm install failed: {e}")
        
        # Run tests with timeout
        try:
            # Use shell=True on Windows to find npm in PATH
            test_cmd = "npm test" if is_windows() else ["npm", "test"]
            result = subprocess.run(
                test_cmd,
                cwd=temp_path,
                capture_output=True,
                text=True,
                timeout=timeout,
                shell=is_windows(),
            )
            
            stdout = result.stdout
            stderr = result.stderr
            
            # Parse Jest output
            status, passed, total = _parse_jest_output(stdout, stderr, result.returncode)
            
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
        except Exception as e:
            return {
                "status": "runtime_error",
                "passed_tests": 0,
                "total_tests": 0,
                "stderr": str(e),
                "stdout": "",
            }


def _parse_jest_output(stdout: str, stderr: str, return_code: int) -> tuple:
    """Parse Jest test output to extract status and test counts."""
    # Combine stdout and stderr (Jest outputs to both)
    combined_output = stdout + "\n" + stderr
    
    # Check for compilation/syntax errors
    if "SyntaxError" in combined_output or "ReferenceError" in combined_output or "TypeError" in combined_output:
        if "Cannot find module" in combined_output or "require is not defined" in combined_output:
            return ("compile_error", 0, 0)
        return ("runtime_error", 0, 0)
    
    # Try to extract test results from Jest output
    # Jest format: "Tests: X passed, Y total" or "Tests:        X passed, Y total"
    passed_match = re.search(r"Tests:\s+(\d+)\s+passed", combined_output)
    total_match = re.search(r"Tests:\s+\d+\s+passed.*?(\d+)\s+total", combined_output)
    
    if passed_match and total_match:
        passed = int(passed_match.group(1))
        total = int(total_match.group(1))
        
        if return_code == 0 and passed == total:
            status = "pass"
        elif passed > 0:
            status = "wrong_answer"
        else:
            status = "wrong_answer"
        
        return (status, passed, total)
    
    # Alternative format: "X passed, Y total" (without "Tests:")
    passed_match2 = re.search(r"(\d+)\s+passed.*?(\d+)\s+total", combined_output)
    if passed_match2:
        passed = int(passed_match2.group(1))
        total = int(passed_match2.group(2))
        
        if return_code == 0 and passed == total:
            status = "pass"
        elif passed > 0:
            status = "wrong_answer"
        else:
            status = "wrong_answer"
        
        return (status, passed, total)
    
    # Fallback: try to count test cases from output
    # Look for checkmarks (✓) or PASS indicators
    test_failures = len(re.findall(r"FAIL|✕|×", combined_output))
    test_passes = len(re.findall(r"PASS|✓|√", combined_output))
    
    if test_failures == 0 and test_passes > 0:
        # If we see passes but no failures, and return code is 0, it's a pass
        if return_code == 0:
            return ("pass", test_passes, test_passes)
        else:
            return ("wrong_answer", test_passes, test_passes)
    elif test_passes > 0 or test_failures > 0:
        total = test_passes + test_failures
        return ("wrong_answer", test_passes, total)
    
    # If we can't parse, check return code
    if return_code != 0:
        if "SyntaxError" in combined_output or "ReferenceError" in combined_output:
            return ("compile_error", 0, 0)
        return ("runtime_error", 0, 0)
    
    # If return code is 0 but we can't parse, assume success
    if return_code == 0:
        return ("pass", 0, 0)
    
    return ("runtime_error", 0, 0)
