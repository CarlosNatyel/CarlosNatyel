import os
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))


@pytest.fixture
def pasta_tmp(tmp_path, monkeypatch):
    """Executa cada teste em uma pasta temporária (o código usa caminhos relativos)."""
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.fixture
def estado():
    from connect4 import new_state
    return new_state()
