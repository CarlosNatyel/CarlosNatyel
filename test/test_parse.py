"""Interpretação do texto da Issue (parse_move e is_reset)."""
import pytest

from process_move import is_reset, parse_move


@pytest.mark.parametrize("titulo,corpo,esperado", [
    ("Move: 4", "Jogada: coluna 4", 4),
    ("Move: 1", "", 1),
    ("Move: 7", "", 7),
    ("jogada coluna 3", "", 3),
    ("MOVE: 5", "", 5),
    ("column 2", "", 2),
    ("4", "", 4),
    ("", "quero a coluna 6", 6),
])
def test_formatos_aceitos(titulo, corpo, esperado):
    assert parse_move(titulo, corpo) == esperado


@pytest.mark.parametrize("titulo,corpo", [
    ("Move: 10", ""), ("Move: 0", ""), ("Move: 8", ""),
    ("oi", "tudo bem?"), ("", ""),
])
def test_formatos_rejeitados(titulo, corpo):
    assert parse_move(titulo, corpo) is None


def test_primeira_ocorrencia_vale():
    assert parse_move("Move: 2", "Jogada: coluna 6") == 2


def test_reset_reconhecido():
    assert is_reset("Reset", "Reiniciar o jogo")
    assert is_reset("reset", "")
    assert not is_reset("Move: 3", "Jogada: coluna 3")
