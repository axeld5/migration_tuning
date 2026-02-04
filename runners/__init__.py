"""Test runners for different programming languages."""
from .js_runner import run_js_test
from .cpp_runner import run_cpp_test
from .rust_runner import run_rust_test

__all__ = ["run_js_test", "run_cpp_test", "run_rust_test"]
