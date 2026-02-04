"""Convert Python tests to JavaScript, C++, and Rust."""
import ast
import json
import re
from pathlib import Path
from typing import Any, Dict, List


def parse_python_assert(test_str: str) -> tuple:
    """Parse a Python assert statement into (function_call, expected_value)."""
    # Remove 'assert' keyword and strip whitespace
    test_str = test_str.replace("assert", "").strip()
    
    # Split on == or !=
    if "==" in test_str:
        parts = test_str.split("==", 1)
        operator = "=="
    elif "!=" in test_str:
        parts = test_str.split("!=", 1)
        operator = "!="
    else:
        # Try to parse as function call with comparison
        match = re.match(r"(.+?)\s*(==|!=)\s*(.+)", test_str)
        if match:
            parts = [match.group(1), match.group(3)]
            operator = match.group(2)
        else:
            return None, None, None
    
    function_call = parts[0].strip()
    expected_value = parts[1].strip()
    
    return function_call, expected_value, operator


def convert_python_value_to_js(value_str: str) -> str:
    """Convert Python value to JavaScript equivalent."""
    value_str = value_str.strip()
    
    # Try to parse as Python literal
    try:
        # Use ast.literal_eval to safely parse Python literals
        parsed = ast.literal_eval(value_str)
        
        if isinstance(parsed, bool):
            return "true" if parsed else "false"
        elif isinstance(parsed, (int, float)):
            return str(parsed)
        elif isinstance(parsed, str):
            return json.dumps(parsed)
        elif isinstance(parsed, (list, tuple)):
            items = [convert_python_value_to_js(str(item)) for item in parsed]
            return "[" + ", ".join(items) + "]"
        elif isinstance(parsed, dict):
            items = []
            for k, v in parsed.items():
                # Handle tuple keys and other non-JSON-serializable keys
                if isinstance(k, (tuple, list)):
                    key = "[" + ", ".join([convert_python_value_to_js(str(item)) for item in k]) + "]"
                elif isinstance(k, str):
                    key = json.dumps(k)
                else:
                    key = str(k)
                val = convert_python_value_to_js(str(v))
                items.append(f"{key}: {val}")
            return "{" + ", ".join(items) + "}"
        elif parsed is None:
            return "null"
    except (ValueError, SyntaxError):
        pass
    
    # Fallback: try to handle common patterns
    if value_str == "True":
        return "true"
    elif value_str == "False":
        return "false"
    elif value_str == "None":
        return "null"
    elif value_str.startswith("[") and value_str.endswith("]"):
        # Array literal
        return value_str.replace("'", '"')
    elif value_str.startswith("{") and value_str.endswith("}"):
        # Object literal
        return value_str.replace("'", '"')
    
    return value_str


def convert_python_value_to_cpp(value_str: str) -> str:
    """Convert Python value to C++ equivalent."""
    value_str = value_str.strip()
    
    try:
        parsed = ast.literal_eval(value_str)
        
        if isinstance(parsed, bool):
            return "true" if parsed else "false"
        elif isinstance(parsed, int):
            return str(parsed)
        elif isinstance(parsed, float):
            return str(parsed) + "f" if "." in str(parsed) else str(parsed) + ".0f"
        elif isinstance(parsed, str):
            return json.dumps(parsed)
        elif isinstance(parsed, (list, tuple)):
            if not parsed:
                return "{}"
            items = [convert_python_value_to_cpp(str(item)) for item in parsed]
            return "{" + ", ".join(items) + "}"
        elif isinstance(parsed, dict):
            # C++ doesn't have native dict literals, would need std::map or similar
            # Convert dict to a string representation, handling tuple keys
            items = []
            for k, v in parsed.items():
                # Handle tuple keys
                if isinstance(k, (tuple, list)):
                    key_str = "{" + ", ".join([convert_python_value_to_cpp(str(item)) for item in k]) + "}"
                elif isinstance(k, str):
                    key_str = json.dumps(k)
                else:
                    key_str = str(k)
                val_str = convert_python_value_to_cpp(str(v))
                items.append(f"{key_str}: {val_str}")
            return "{" + ", ".join(items) + "}"
        elif parsed is None:
            return "nullptr"
    except (ValueError, SyntaxError):
        pass
    
    # Fallback
    if value_str == "True":
        return "true"
    elif value_str == "False":
        return "false"
    elif value_str == "None":
        return "nullptr"
    elif value_str.startswith("[") and value_str.endswith("]"):
        # Convert to C++ initializer list
        inner = value_str[1:-1]
        return "{" + inner + "}"
    
    return value_str


def convert_python_value_to_rust(value_str: str) -> str:
    """Convert Python value to Rust equivalent."""
    value_str = value_str.strip()
    
    try:
        parsed = ast.literal_eval(value_str)
        
        if isinstance(parsed, bool):
            return "true" if parsed else "false"
        elif isinstance(parsed, int):
            return str(parsed)
        elif isinstance(parsed, float):
            return str(parsed)
        elif isinstance(parsed, str):
            return json.dumps(parsed)
        elif isinstance(parsed, (list, tuple)):
            items = [convert_python_value_to_rust(str(item)) for item in parsed]
            return "vec![" + ", ".join(items) + "]"
        elif isinstance(parsed, dict):
            # Rust HashMap or BTreeMap - for now use a simple representation
            items = []
            for k, v in parsed.items():
                # Handle tuple keys
                if isinstance(k, (tuple, list)):
                    key = "(" + ", ".join([convert_python_value_to_rust(str(item)) for item in k]) + ")"
                elif isinstance(k, str):
                    key = json.dumps(k)
                else:
                    key = str(k)
                val = convert_python_value_to_rust(str(v))
                items.append(f"({key}, {val})")
            return "vec![" + ", ".join(items) + "]"
        elif parsed is None:
            return "None"
    except (ValueError, SyntaxError):
        pass
    
    # Fallback
    if value_str == "True":
        return "true"
    elif value_str == "False":
        return "false"
    elif value_str == "None":
        return "None"
    elif value_str.startswith("[") and value_str.endswith("]"):
        # Convert to Rust vec!
        inner = value_str[1:-1]
        # Try to parse inner items
        try:
            items = ast.literal_eval(value_str)
            rust_items = [convert_python_value_to_rust(str(item)) for item in items]
            return "vec![" + ", ".join(rust_items) + "]"
        except:
            return "vec![" + inner + "]"
    
    return value_str


def convert_function_call_to_js(function_call: str, signature: str) -> str:
    """Convert Python function call to JavaScript."""
    # Extract function name from signature
    func_name_match = re.match(r"(\w+)\(", signature)
    if func_name_match:
        func_name = func_name_match.group(1)
    else:
        # Fallback: try to extract from function_call
        func_name_match = re.match(r"(\w+)\(", function_call)
        func_name = func_name_match.group(1) if func_name_match else function_call.split("(")[0]
    
    # Extract arguments from function call
    match = re.match(rf"{re.escape(func_name)}\s*\((.*)\)", function_call)
    if match:
        args_str = match.group(1)
        # Parse arguments (simple approach - split by comma, but be careful with nested structures)
        args = []
        current_arg = ""
        depth = 0
        for char in args_str:
            if char in "([{":
                depth += 1
                current_arg += char
            elif char in ")]}":
                depth -= 1
                current_arg += char
            elif char == "," and depth == 0:
                args.append(current_arg.strip())
                current_arg = ""
            else:
                current_arg += char
        if current_arg.strip():
            args.append(current_arg.strip())
        
        # Convert each argument
        js_args = [convert_python_value_to_js(arg) for arg in args]
        return f"{func_name}({', '.join(js_args)})"
    
    return function_call


def convert_function_call_to_cpp(function_call: str, signature: str) -> str:
    """Convert Python function call to C++."""
    func_name_match = re.match(r"(\w+)\(", signature)
    if func_name_match:
        func_name = func_name_match.group(1)
    else:
        func_name_match = re.match(r"(\w+)\(", function_call)
        func_name = func_name_match.group(1) if func_name_match else function_call.split("(")[0]
    
    match = re.match(rf"{re.escape(func_name)}\s*\((.*)\)", function_call)
    if match:
        args_str = match.group(1)
        args = []
        current_arg = ""
        depth = 0
        for char in args_str:
            if char in "([{":
                depth += 1
                current_arg += char
            elif char in ")]}":
                depth -= 1
                current_arg += char
            elif char == "," and depth == 0:
                args.append(current_arg.strip())
                current_arg = ""
            else:
                current_arg += char
        if current_arg.strip():
            args.append(current_arg.strip())
        
        cpp_args = [convert_python_value_to_cpp(arg) for arg in args]
        return f"{func_name}({', '.join(cpp_args)})"
    
    return function_call


def convert_function_call_to_rust(function_call: str, signature: str) -> str:
    """Convert Python function call to Rust."""
    func_name_match = re.match(r"(\w+)\(", signature)
    if func_name_match:
        func_name = func_name_match.group(1)
    else:
        func_name_match = re.match(r"(\w+)\(", function_call)
        func_name = func_name_match.group(1) if func_name_match else function_call.split("(")[0]
    
    match = re.match(rf"{re.escape(func_name)}\s*\((.*)\)", function_call)
    if match:
        args_str = match.group(1)
        args = []
        current_arg = ""
        depth = 0
        for char in args_str:
            if char in "([{":
                depth += 1
                current_arg += char
            elif char in ")]}":
                depth -= 1
                current_arg += char
            elif char == "," and depth == 0:
                args.append(current_arg.strip())
                current_arg = ""
            else:
                current_arg += char
        if current_arg.strip():
            args.append(current_arg.strip())
        
        rust_args = [convert_python_value_to_rust(arg) for arg in args]
        return f"{func_name}({', '.join(rust_args)})"
    
    return function_call


def generate_js_test(problem_id: int, tests: List[str], signature: str) -> str:
    """Generate JavaScript test file."""
    lines = [
        "// Generated test file",
        f"// Problem ID: {problem_id}",
        "",
        "const { " + signature.split("(")[0] + " } = require('./solution');",
        "",
        "describe('Tests', () => {",
    ]
    
    for i, test in enumerate(tests):
        func_call, expected, operator = parse_python_assert(test)
        if func_call and expected:
            js_func_call = convert_function_call_to_js(func_call, signature)
            js_expected = convert_python_value_to_js(expected)
            
            if operator == "==":
                lines.append(f"  test('test {i + 1}', () => {{")
                lines.append(f"    expect({js_func_call}).toBe({js_expected});")
                lines.append("  });")
            elif operator == "!=":
                lines.append(f"  test('test {i + 1}', () => {{")
                lines.append(f"    expect({js_func_call}).not.toBe({js_expected});")
                lines.append("  });")
    
    lines.append("});")
    return "\n".join(lines)


def generate_cpp_test(problem_id: int, tests: List[str], signature: str) -> str:
    """Generate C++ test file."""
    lines = [
        "// Generated test file",
        f"// Problem ID: {problem_id}",
        "",
        "#include <catch2/catch.hpp>",
        "#include \"solution.hpp\"",
        "",
        "TEST_CASE(\"Tests\") {",
    ]
    
    for i, test in enumerate(tests):
        func_call, expected, operator = parse_python_assert(test)
        if func_call and expected:
            cpp_func_call = convert_function_call_to_cpp(func_call, signature)
            cpp_expected = convert_python_value_to_cpp(expected)
            
            if operator == "==":
                lines.append(f"  SECTION(\"test {i + 1}\") {{")
                lines.append(f"    REQUIRE({cpp_func_call} == {cpp_expected});")
                lines.append("  }")
            elif operator == "!=":
                lines.append(f"  SECTION(\"test {i + 1}\") {{")
                lines.append(f"    REQUIRE({cpp_func_call} != {cpp_expected});")
                lines.append("  }")
    
    lines.append("}")
    return "\n".join(lines)


def generate_rust_test(problem_id: int, tests: List[str], signature: str) -> str:
    """Generate Rust test file."""
    lines = [
        "// Generated test file",
        f"// Problem ID: {problem_id}",
        "",
        "#[cfg(test)]",
        "mod tests {",
        "    use super::*;",
        "",
    ]
    
    for i, test in enumerate(tests):
        func_call, expected, operator = parse_python_assert(test)
        if func_call and expected:
            rust_func_call = convert_function_call_to_rust(func_call, signature)
            rust_expected = convert_python_value_to_rust(expected)
            
            if operator == "==":
                lines.append(f"    #[test]")
                lines.append(f"    fn test_{i + 1}() {{")
                lines.append(f"        assert_eq!({rust_func_call}, {rust_expected});")
                lines.append("    }")
                lines.append("")
            elif operator == "!=":
                lines.append(f"    #[test]")
                lines.append(f"    fn test_{i + 1}() {{")
                lines.append(f"        assert_ne!({rust_func_call}, {rust_expected});")
                lines.append("    }")
                lines.append("")
    
    lines.append("}")
    return "\n".join(lines)


def process_canonical_file(canonical_path: Path, output_base: Path):
    """Process a single canonical file and generate tests."""
    with open(canonical_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    problem_id = data["problem_id"]
    tests = data["raw_python_tests"]
    signature = data["extracted_function_signature"]
    
    # Generate JavaScript test
    js_dir = output_base / "js"
    js_dir.mkdir(parents=True, exist_ok=True)
    js_content = generate_js_test(problem_id, tests, signature)
    js_path = js_dir / f"{problem_id}.test.js"
    with open(js_path, "w", encoding="utf-8") as f:
        f.write(js_content)
    
    # Generate C++ test
    cpp_dir = output_base / "cpp"
    cpp_dir.mkdir(parents=True, exist_ok=True)
    cpp_content = generate_cpp_test(problem_id, tests, signature)
    cpp_path = cpp_dir / f"{problem_id}.test.cpp"
    with open(cpp_path, "w", encoding="utf-8") as f:
        f.write(cpp_content)
    
    # Generate Rust test
    rust_dir = output_base / "rust"
    rust_dir.mkdir(parents=True, exist_ok=True)
    rust_content = generate_rust_test(problem_id, tests, signature)
    rust_path = rust_dir / f"{problem_id}.test.rs"
    with open(rust_path, "w", encoding="utf-8") as f:
        f.write(rust_content)
    
    return js_path, cpp_path, rust_path


def main():
    """Main function to convert tests."""
    canonical_dir = Path("data/canonical")
    output_dir = Path("gen/tests")
    
    splits = ["train", "eval"]
    
    total = 0
    for split in splits:
        split_dir = canonical_dir / split
        if not split_dir.exists():
            print(f"Warning: {split_dir} not found, skipping...")
            continue
        
        print(f"Processing {split} split...")
        count = 0
        
        for json_file in split_dir.glob("*.json"):
            try:
                process_canonical_file(json_file, output_dir)
                count += 1
            except Exception as e:
                print(f"Error processing {json_file}: {e}")
        
        print(f"Processed {count} files from {split}")
        total += count
    
    print(f"Done! Generated tests for {total} problems.")


if __name__ == "__main__":
    main()
