"""C++ test runner using Catch2."""
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, Optional


def run_cpp_test(
    test_id: int,
    solution_code: str,
    test_file_path: Optional[Path] = None,
    timeout: int = 10,
    base_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Run C++ tests for a given problem ID.
    
    Args:
        test_id: Problem ID
        solution_code: C++ solution code (header + implementation or just implementation)
        test_file_path: Path to test file (if None, will look in gen/tests/cpp/)
        timeout: Timeout in seconds
        base_dir: Base directory for test files (defaults to current directory)
    
    Returns:
        Dictionary with status, passed_tests, total_tests, stderr, stdout
    """
    if base_dir is None:
        base_dir = Path(".")
    
    # Find test file if not provided
    if test_file_path is None:
        test_file_path = base_dir / "gen" / "tests" / "cpp" / f"{test_id}.test.cpp"
    
    if not test_file_path.exists():
        return {
            "status": "compile_error",
            "passed_tests": 0,
            "total_tests": 0,
            "stderr": f"Test file not found: {test_file_path}",
            "stdout": "",
        }
    
    # Create temporary directory
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        
        # Determine if solution is header or implementation
        # If it contains function definitions (not just declarations), treat as .cpp
        has_definition = re.search(r'\{[^}]*\}', solution_code, re.MULTILINE)
        
        if has_definition:
            # Write as .cpp file
            solution_cpp_path = temp_path / "solution.cpp"
            solution_cpp_path.write_text(solution_code, encoding="utf-8")
            
            # Create header file (extract declarations)
            solution_hpp_path = temp_path / "solution.hpp"
            header_content = _extract_header_from_cpp(solution_code)
            solution_hpp_path.write_text(header_content, encoding="utf-8")
        else:
            # Write as header file
            solution_hpp_path = temp_path / "solution.hpp"
            solution_hpp_path.write_text(solution_code, encoding="utf-8")
        
        # Copy test file
        test_content = test_file_path.read_text(encoding="utf-8")
        test_path = temp_path / "test.cpp"
        test_path.write_text(test_content, encoding="utf-8")
        
        # Create main.cpp that includes test
        main_content = """
#define CATCH_CONFIG_MAIN
#include "test.cpp"
"""
        main_path = temp_path / "main.cpp"
        main_path.write_text(main_content, encoding="utf-8")
        
        # Try to compile
        executable_path = temp_path / "test_executable"
        
        try:
            # Check for local Catch2 installation
            catch2_include = None
            local_catch2 = Path("third_party/catch2/catch.hpp")
            if local_catch2.exists():
                catch2_include = f"-I{local_catch2.parent.absolute()}"
            
            # Compile with Catch2
            compile_cmd = [
                "g++",
                "-std=c++17",
                "-o", str(executable_path),
                str(main_path),
                str(solution_cpp_path) if has_definition else "",
            ]
            if catch2_include:
                compile_cmd.insert(1, catch2_include)
            compile_cmd = [c for c in compile_cmd if c]  # Remove empty strings
            
            compile_result = subprocess.run(
                compile_cmd,
                cwd=temp_path,
                capture_output=True,
                text=True,
                timeout=30,
            )
            
            if compile_result.returncode != 0:
                return {
                    "status": "compile_error",
                    "passed_tests": 0,
                    "total_tests": 0,
                    "stderr": compile_result.stderr,
                    "stdout": compile_result.stdout,
                }
            
            # Run the executable
            run_result = subprocess.run(
                [str(executable_path)],
                cwd=temp_path,
                capture_output=True,
                text=True,
                timeout=timeout,
            )
            
            stdout = run_result.stdout
            stderr = run_result.stderr
            
            # Parse Catch2 output
            status, passed, total = _parse_catch2_output(stdout, stderr, run_result.returncode)
            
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
                "stderr": "g++ compiler not found. Please install g++.",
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


def _extract_header_from_cpp(cpp_code: str) -> str:
    """Extract function declarations from C++ implementation."""
    # Simple extraction: find function definitions and convert to declarations
    lines = []
    in_function = False
    brace_count = 0
    
    for line in cpp_code.split('\n'):
        if '{' in line:
            brace_count += line.count('{')
            in_function = True
            # Convert definition to declaration
            decl_line = line.split('{')[0].strip()
            if decl_line and not decl_line.startswith('//'):
                lines.append(decl_line + ';')
        elif '}' in line:
            brace_count -= line.count('}')
            if brace_count == 0:
                in_function = False
        elif not in_function and line.strip() and not line.strip().startswith('//'):
            lines.append(line)
    
    return '\n'.join(lines)


def _parse_catch2_output(stdout: str, stderr: str, return_code: int) -> tuple:
    """Parse Catch2 test output to extract status and test counts."""
    # Catch2 format: "X passed, Y failed, Z total assertions"
    passed_match = re.search(r"(\d+)\s+passed", stdout)
    failed_match = re.search(r"(\d+)\s+failed", stdout)
    total_match = re.search(r"(\d+)\s+test", stdout) or re.search(r"(\d+)\s+assertion", stdout)
    
    if passed_match:
        passed = int(passed_match.group(1))
        failed = int(failed_match.group(1)) if failed_match else 0
        total = passed + failed
        
        if return_code == 0 and failed == 0:
            status = "pass"
        elif passed > 0:
            status = "wrong_answer"
        else:
            status = "wrong_answer"
        
        return (status, passed, total)
    
    # Fallback: count sections
    sections = len(re.findall(r"SECTION", stdout))
    if sections > 0:
        if return_code == 0:
            return ("pass", sections, sections)
        else:
            return ("wrong_answer", 0, sections)
    
    # Check for compilation errors
    if "error:" in stderr.lower() or "undefined reference" in stderr.lower():
        return ("compile_error", 0, 0)
    
    if return_code != 0:
        return ("runtime_error", 0, 0)
    
    return ("runtime_error", 0, 0)
