"""Renderização do tabuleiro em SVG."""
import xml.dom.minidom

from connect4 import COLS, ROWS, apply_move, new_state
from render_svg import render_svg


def test_svg_bem_formado():
    xml.dom.minidom.parseString(render_svg(new_state()["board"]))


def test_tabuleiro_vazio_tem_42_buracos():
    svg = render_svg(new_state()["board"])
    assert svg.count('fill="#0D47A1"/>') == ROWS * COLS


def test_pecas_vermelhas_e_amarelas():
    s = new_state()
    apply_move(s, 0); apply_move(s, 1)
    svg = render_svg(s["board"], last_move=s["last_move"])
    assert "url(#redGrad)" in svg and "url(#yellowGrad)" in svg


def test_ultima_jogada_destacada():
    s = new_state()
    apply_move(s, 3)
    com = render_svg(s["board"], last_move=s["last_move"])
    sem = render_svg(s["board"])
    assert 'stroke="#FFFFFF"' in com and 'stroke="#FFFFFF"' not in sem


def test_numeros_das_colunas():
    svg = render_svg(new_state()["board"])
    for c in range(1, COLS + 1):
        assert f">{c}</text>" in svg


def test_gradientes_definidos():
    svg = render_svg(new_state()["board"])
    assert 'id="redGrad"' in svg and 'id="yellowGrad"' in svg
