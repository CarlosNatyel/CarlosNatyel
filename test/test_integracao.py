"""Fluxo completo: Issue -> process_move.main -> estado, README e result.txt."""
import json
from pathlib import Path

import pytest

import process_move


def rodar(monkeypatch, titulo, corpo="", repo="CarlosNatyel/CarlosNatyel"):
    monkeypatch.setenv("ISSUE_TITLE", titulo)
    monkeypatch.setenv("ISSUE_BODY", corpo)
    monkeypatch.setenv("REPO", repo)
    return process_move.main()


def estado():
    return json.loads(Path("game_state.json").read_text(encoding="utf-8"))


def test_jogada_valida_atualiza_estado_e_arquivos(pasta_tmp, monkeypatch):
    assert rodar(monkeypatch, "Move: 4", "Jogada: coluna 4") == 0
    s = estado()
    assert s["board"][5][3] == "R" and s["current_player"] == "Y"
    assert Path("README.md").exists() and Path("board.svg").exists()
    assert "✅" in Path("result.txt").read_text(encoding="utf-8")


def test_alternancia_em_duas_issues(pasta_tmp, monkeypatch):
    rodar(monkeypatch, "Move: 1"); rodar(monkeypatch, "Move: 1")
    s = estado()
    assert s["board"][5][0] == "R" and s["board"][4][0] == "Y"


def test_formato_invalido_nao_altera_estado(pasta_tmp, monkeypatch):
    rodar(monkeypatch, "Move: 1")
    antes = Path("game_state.json").read_text(encoding="utf-8")
    assert rodar(monkeypatch, "Move: 10") == 1
    assert Path("game_state.json").read_text(encoding="utf-8") == antes
    assert "Não consegui identificar" in Path("result.txt").read_text(encoding="utf-8")


def test_coluna_cheia_nao_altera_estado(pasta_tmp, monkeypatch):
    for _ in range(6):
        rodar(monkeypatch, "Move: 1")
    antes = Path("game_state.json").read_text(encoding="utf-8")
    assert rodar(monkeypatch, "Move: 1") == 1
    assert Path("game_state.json").read_text(encoding="utf-8") == antes


def test_reset_zera_o_jogo(pasta_tmp, monkeypatch):
    rodar(monkeypatch, "Move: 2"); rodar(monkeypatch, "Move: 3")
    assert rodar(monkeypatch, "Reset", "Reiniciar o jogo") == 0
    s = estado()
    assert s["move_history"] == [] and s["current_player"] == "R"


def test_reset_funciona_no_meio_da_partida(pasta_tmp, monkeypatch):
    rodar(monkeypatch, "Move: 2")
    rodar(monkeypatch, "Reset")
    assert estado()["move_history"] == []


def test_partida_completa_ate_a_vitoria(pasta_tmp, monkeypatch):
    for c in [1, 1, 2, 2, 3, 3, 4]:
        assert rodar(monkeypatch, f"Move: {c}") == 0
    s = estado()
    assert s["status"] == "finished" and s["winner"] == "R"
    assert "Começar nova partida" in Path("README.md").read_text(encoding="utf-8")


def test_jogada_apos_fim_rejeitada(pasta_tmp, monkeypatch):
    for c in [1, 1, 2, 2, 3, 3, 4]:
        rodar(monkeypatch, f"Move: {c}")
    assert rodar(monkeypatch, "Move: 5") == 1
    assert "encerrado" in Path("result.txt").read_text(encoding="utf-8")


def test_sem_variavel_repo_falha(pasta_tmp, monkeypatch):
    monkeypatch.setenv("ISSUE_TITLE", "Move: 1")
    monkeypatch.setenv("ISSUE_BODY", "")
    monkeypatch.delenv("REPO", raising=False)
    assert process_move.main() == 1
