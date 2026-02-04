"""Download Catch2 single header for C++ testing."""
import urllib.request
from pathlib import Path


def download_catch2():
    """Download Catch2 single header file."""
    catch2_url = "https://github.com/catchorg/Catch2/releases/download/v3.5.4/catch_amalgamated.hpp"
    output_dir = Path("third_party") / "catch2"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "catch.hpp"
    
    print(f"Downloading Catch2 from {catch2_url}...")
    try:
        urllib.request.urlretrieve(catch2_url, output_file)
        print(f"✓ Catch2 downloaded to {output_file}")
        print(f"\nTo use it, set CATCH2_INCLUDE_PATH environment variable:")
        print(f"  export CATCH2_INCLUDE_PATH={output_file.parent.absolute()}")
        return True
    except Exception as e:
        print(f"✗ Failed to download Catch2: {e}")
        print("\nManual installation:")
        print("1. Download from: https://github.com/catchorg/Catch2/releases")
        print("2. Extract catch.hpp to third_party/catch2/")
        return False


if __name__ == "__main__":
    download_catch2()
