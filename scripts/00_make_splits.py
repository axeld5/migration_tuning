"""Load MBPP dataset and save as JSONL."""
import json
import shutil
from pathlib import Path

from datasets import load_dataset


def main():
    # Load MBPP dataset from HuggingFace
    print("Loading MBPP dataset...")
    dataset = load_dataset("mbpp")
    
    # Create output directory
    output_dir = Path("data/mbpp_raw")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Save each split as JSONL
    for split_name, split_data in dataset.items():
        output_path = output_dir / f"{split_name}.jsonl"
        print(f"Saving {split_name} split to {output_path}...")
        
        with open(output_path, "w", encoding="utf-8") as f:
            for example in split_data:
                f.write(json.dumps(example, ensure_ascii=False) + "\n")
        
        print(f"Saved {len(split_data)} examples to {output_path}")
    
    # Copy train and validation splits to splits folder
    splits_dir = Path("data/splits")
    splits_dir.mkdir(parents=True, exist_ok=True)
    
    for split_name in ["train", "validation"]:
        source_path = output_dir / f"{split_name}.jsonl"
        dest_path = splits_dir / f"{split_name}.jsonl"
        
        if source_path.exists():
            print(f"Copying {split_name}.jsonl to {dest_path}...")
            shutil.copy2(source_path, dest_path)
            print(f"Copied {split_name}.jsonl to splits folder")
        else:
            print(f"Warning: {source_path} not found, skipping...")
    
    print("Done!")


if __name__ == "__main__":
    main()
