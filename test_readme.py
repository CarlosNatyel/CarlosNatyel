"""Geração do README."""
from urllib.parse import unquote

from connect4 import apply_move, new_state
from generate_readme import generate

REPO = "CarlosNatyel/CarlosNatyel"


def test_inicio_tem_sete_links(pasta_tmp):
    md = generate(new_state(), REPO)
    assert md.count("▶ Jogar na coluna") == 7


def test_link_preenche_titulo_e_corpo(pasta_tmp):
    md = generate(new_state(), REPO)
    assert "issues/new?title=Move%3A%204&body=Jogada%3A%20coluna%204" in md
    assert unquote("Move%3A%204") == "Move: 4"


def test_cache_busting_acompanha_jogadas(pasta_tmp):
    s = new_state()
    assert "board.svg?v=0" in generate(s, REPO)
    apply_move(s, 0); apply_move(s, 1)
    assert "board.svg?v=2" in generate(s, REPO)


def test_coluna_cheia_sem_link(pasta_tmp):
    s = new_state()
    for i in range(6):
        s["board"][i][2] = "R" if i % 2 else "Y"
    md = generate(s, REPO)
    assert "coluna 3](" not in md and md.count("▶ Jogar na coluna") == 6


def test_vitoria_mostra_botao_de_reinicio(pasta_tmp):
    s = new_state()
    for c in [0, 0, 1, 1, 2, 2, 3]:
        apply_move(s, c)
    md = generate(s, REPO)
    assert "Começar nova partida" in md and "▶ Jogar na coluna" not in md


def test_empate_mostra_mensagem(pasta_tmp):
    s = new_state()
    s["status"], s["winner"] = "finished", "draw"
    s["board"] = [list(l) for l in ["RYRYRYY", "RYRYRYR", "YRYRYRY", "YRYRYRY", "RYRYRYR", "RYRYRYR"]]
    md = generate(s, REPO)
    assert "Empate" in md and "Começar nova partida" in md


def test_historico_limita_cinco(pasta_tmp):
    s = new_state()
    for c in [0, 1, 2, 3, 4, 5, 6]:
        apply_move(s, c)
    md = generate(s, REPO)
    assert md.count("coluna **") == 5
