import sys
import os

# Ensure the project root is on sys.path so `agents`, `db`, etc. are importable
sys.path.insert(0, os.path.dirname(__file__))


def pytest_configure(config):
    config.addinivalue_line("markers", "integration: marks tests requiring live services (Ollama, real APIs)")
