"""Test solution 511 in all languages."""
import json
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from runners import run_js_test, run_cpp_test, run_rust_test


def main():
    base_dir = Path(".")
    
    # Check if solutions exist
    js_path = base_dir / "gen" / "solutions" / "js" / "511.js"
    cpp_path = base_dir / "gen" / "solutions" / "cpp" / "511.cpp"
    rust_path = base_dir / "gen" / "solutions" / "rust" / "511.rs"
    
    if not js_path.exists():
        print(f"Error: {js_path} not found")
        return
    if not cpp_path.exists():
        print(f"Error: {cpp_path} not found")
        return
    if not rust_path.exists():
        print(f"Error: {rust_path} not found")
        return
    
    # Read solutions
    js_solution = js_path.read_text(encoding="utf-8")
    
    # For C++, provide just the implementation (runner will extract header)
    cpp_impl = cpp_path.read_text(encoding="utf-8")
    # Remove the include line - runner will create the header
    cpp_solution = "\n".join([line for line in cpp_impl.split("\n") if not line.strip().startswith("#include")])
    
    rust_solution = rust_path.read_text(encoding="utf-8")
    
    print("=" * 60)
    print("Testing Solution 511")
    print("=" * 60)
    print()
    
    print("Testing JavaScript solution...")
    print("-" * 60)
    js_result = run_js_test(511, js_solution, timeout=60)
    print(f"Status: {js_result['status']}")
    print(f"Passed: {js_result['passed_tests']}/{js_result['total_tests']}")
    if js_result['stderr']:
        print(f"Errors: {js_result['stderr'][:200]}...")
    print(json.dumps(js_result, indent=2))
    print()
    
    print("Testing C++ solution...")
    print("-" * 60)
    cpp_result = run_cpp_test(511, cpp_solution, timeout=60)
    print(f"Status: {cpp_result['status']}")
    print(f"Passed: {cpp_result['passed_tests']}/{cpp_result['total_tests']}")
    if cpp_result['stderr']:
        print(f"Errors: {cpp_result['stderr'][:200]}...")
    print(json.dumps(cpp_result, indent=2))
    print()
    
    print("Testing Rust solution...")
    print("-" * 60)
    rust_result = run_rust_test(511, rust_solution, timeout=60)
    print(f"Status: {rust_result['status']}")
    print(f"Passed: {rust_result['passed_tests']}/{rust_result['total_tests']}")
    if rust_result['stderr']:
        print(f"Errors: {rust_result['stderr'][:200]}...")
    print(json.dumps(rust_result, indent=2))
    print()
    
    # Summary
    print("=" * 60)
    print("Summary")
    print("=" * 60)
    print(f"JavaScript: {js_result['status']} ({js_result['passed_tests']}/{js_result['total_tests']})")
    print(f"C++:        {cpp_result['status']} ({cpp_result['passed_tests']}/{cpp_result['total_tests']})")
    print(f"Rust:       {rust_result['status']} ({rust_result['passed_tests']}/{rust_result['total_tests']})")


if __name__ == "__main__":
    main()
