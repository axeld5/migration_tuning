"""Canonicalize MBPP dataset into structured format."""
import ast
import json
import re
from pathlib import Path
from typing import Any, Dict, Optional


def extract_function_signature(code: str) -> Optional[str]:
    """Extract function signature from code."""
    try:
        tree = ast.parse(code)
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                # Get function name and arguments
                args = []
                for arg in node.args.args:
                    arg_str = arg.arg
                    if arg.annotation:
                        arg_str += f": {ast.unparse(arg.annotation)}"
                    args.append(arg_str)
                
                signature = f"{node.name}({', '.join(args)})"
                if node.returns:
                    signature += f" -> {ast.unparse(node.returns)}"
                return signature
    except Exception:
        pass
    return None


def infer_return_type(code: str) -> str:
    """Infer return type from code (best effort)."""
    return ""


def check_use_bigint(code: str, test_list: list) -> bool:
    """Check if code or tests use big integers."""
    # Check if tests contain very large numbers
    test_str = " ".join(test_list)
    
    # Look for numbers that might require bigint (e.g., > 2^31 or < -2^31)
    # Python ints are arbitrary precision, but we check for very large numbers
    large_number_pattern = r'\b\d{10,}\b'  # 10+ digits
    
    if re.search(large_number_pattern, test_str):
        return True
    
    # Check code for operations that might produce large numbers
    if re.search(large_number_pattern, code):
        return True
    
    # Check for exponentiation or factorial operations that might produce large numbers
    if re.search(r'\*\*|\bfactorial\b', code):
        return True
    
    return False


def process_example(example: Dict[str, Any], split: str, output_dir: Path):
    """Process a single example and save canonicalized version."""
    task_id = example["task_id"]
    prompt = example["text"]
    code = example["code"]
    test_list = example.get("test_list", [])
    
    # Extract function signature
    signature = extract_function_signature(code)
    
    # Infer return type
    return_type = infer_return_type(code)
    
    # Check use_bigint flag
    use_bigint = check_use_bigint(code, test_list)
    
    # Create canonicalized data
    canonical_data = {
        "problem_id": task_id,
        "prompt": prompt,
        "python_reference_solution": code,
        "raw_python_tests": test_list,
        "extracted_function_signature": signature,
        "inferred_return_type": return_type,
        "use_bigint": use_bigint,
    }
    
    # Save to file
    split_dir = output_dir / split
    split_dir.mkdir(parents=True, exist_ok=True)
    
    output_path = split_dir / f"{task_id}.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(canonical_data, f, indent=2, ensure_ascii=False)
    
    return output_path


def main():
    """Main function to canonicalize MBPP dataset."""
    splits_dir = Path("data/splits")
    output_dir = Path("data/canonical")
    
    # Map split files to split names
    split_mapping = {
        "train.jsonl": "train",
        "validation.jsonl": "eval",
    }
    
    for split_file, split_name in split_mapping.items():
        split_path = splits_dir / split_file
        
        if not split_path.exists():
            print(f"Warning: {split_path} not found, skipping...")
            continue
        
        print(f"Processing {split_file}...")
        count = 0
        
        with open(split_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    example = json.loads(line)
                    process_example(example, split_name, output_dir)
                    count += 1
        
        print(f"Processed {count} examples from {split_file}")
    
    print("Done!")


if __name__ == "__main__":
    main()
