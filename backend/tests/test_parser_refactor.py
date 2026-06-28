import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_modules_import():
    services = importlib.import_module("app.services")
    parser = importlib.import_module("app.services.parser")
    assert services is not None
    assert parser is not None
