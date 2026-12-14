"""Lógica do jogo: queda das peças, vitórias, empate e jogadas inválidas."""
import pytest

from connect4 import (COLS, EMPTY, RED, ROWS, YELLOW, apply_move, available_columns,
                      check_win, drop_piece, is_full, is_valid_column, new_state)


def jogar(estado, colunas):
    """Aplica uma sequência de colunas (0-indexadas) e devolve o último resultado."""
    res = None
    for c in colunas:
        res = apply_move(estado, c)
    return res


def test_estado_inicial_vazio():
    s = new_state()
    assert all(c == EMPTY for linha in s["board"] for c in linha)
    assert s["current_player"] == RED and s["status"] == "in_progress"
    assert s["winner"] is None and s["move_history"] == [] and s["last_move"] is None


def test_dimensoes_do_tabuleiro():
    s = new_state()
    assert len(s["board"]) == ROWS == 6 and all(len(l) == COLS == 7 for l in s["board"])


def test_gravidade_primeira_peca_na_base():
    s = new_state()
    assert drop_piece(s, 3) == ROWS - 1
    assert s["board"][ROWS - 1][3] == RED


def test_gravidade_empilha():
    s = new_state()
    drop_piece(s, 2); s["current_player"] = YELLOW
    assert drop_piece(s, 2) == ROWS - 2


def test_alternancia_de_jogadores():
    s = new_state()
    apply_move(s, 0)
    assert s["current_player"] == YELLOW
    apply_move(s, 1)
    assert s["current_player"] == RED


def test_historico_e_ultima_jogada():
    s = new_state()
    apply_move(s, 4)
    assert s["move_history"] == [{"player": RED, "column": 5, "row": 6}]
    assert s["last_move"] == {"player": RED, "column": 5, "row": 6}


@pytest.mark.parametrize("col", [-1, 7, 8, 100])
def test_coluna_fora_do_intervalo_invalida(col):
    s = new_state()
    assert not is_valid_column(s, col)
    ok, _ = apply_move(s, col)
    assert not ok and s["move_history"] == []


def test_coluna_cheia_rejeitada_e_estado_inalterado():
    s = new_state()
    for i in range(ROWS):  # preenche a coluna 0 sem vitória (alternando 2 colunas)
        s["board"][i][0] = RED if i % 2 else YELLOW
    assert not is_valid_column(s, 0)
    antes = [l[:] for l in s["board"]]
    ok, msg = apply_move(s, 0)
    assert not ok and "cheia" in msg
    assert s["board"] == antes


def test_colunas_disponiveis_exclui_cheias():
    s = new_state()
    for i in range(ROWS):
        s["board"][i][2] = RED if i % 2 else YELLOW
    assert 2 not in available_columns(s) and len(available_columns(s)) == 6


def test_vitoria_horizontal():
    s = new_state()
    ok, msg = jogar(s, [0, 0, 1, 1, 2, 2, 3])
    assert ok and s["status"] == "finished" and s["winner"] == RED


def test_vitoria_vertical():
    s = new_state()
    jogar(s, [0, 1, 0, 1, 0, 1, 0])
    assert s["status"] == "finished" and s["winner"] == RED


def test_vitoria_diagonal_crescente():
    s = new_state()
    jogar(s, [0, 1, 1, 2, 3, 2, 2, 3, 3, 6, 3])
    assert s["status"] == "finished" and s["winner"] == RED


def test_vitoria_diagonal_decrescente():
    s = new_state()
    jogar(s, [3, 2, 2, 1, 0, 1, 1, 0, 0, 6, 0])
    assert s["status"] == "finished" and s["winner"] == RED


def test_vitoria_do_amarelo():
    s = new_state()
    jogar(s, [6, 0, 6, 1, 5, 2, 5, 3])
    assert s["winner"] == YELLOW


def test_vitoria_na_borda_direita():
    s = new_state()
    jogar(s, [3, 3, 4, 4, 5, 5, 6])
    assert s["winner"] == RED


def test_tres_em_linha_nao_vence():
    s = new_state()
    jogar(s, [0, 0, 1, 1, 2])
    assert s["status"] == "in_progress" and s["winner"] is None


def test_check_win_direto():
    board = [[EMPTY] * COLS for _ in range(ROWS)]
    for c in range(4):
        board[ROWS - 1][c] = RED
    assert check_win(board, ROWS - 1, 3, RED)
    assert not check_win(board, ROWS - 1, 3, YELLOW)


def test_jogada_apos_vitoria_rejeitada():
    s = new_state()
    jogar(s, [0, 0, 1, 1, 2, 2, 3])
    ok, msg = apply_move(s, 5)
    assert not ok and "encerrado" in msg


def _preencher_empate(s):
    padrao = ["RYRYRYY", "RYRYRYR", "YRYRYRY", "YRYRYRY", "RYRYRYR", "RYRYRYR"]
    s["board"] = [list(l) for l in padrao]


def test_tabuleiro_cheio_detectado():
    s = new_state()
    _preencher_empate(s)
    assert is_full(s["board"])


def test_empate_na_ultima_jogada():
    s = new_state()
    _preencher_empate(s)
    s["board"][0][6] = EMPTY          # libera a última célula
    s["current_player"] = YELLOW
    ok, msg = apply_move(s, 6)
    assert ok and s["status"] == "finished" and s["winner"] == "draw"


def test_empate_nao_tem_quatro_em_linha():
    s = new_state()
    _preencher_empate(s)
    for r in range(ROWS):
        for c in range(COLS):
            assert not check_win(s["board"], r, c, s["board"][r][c])
