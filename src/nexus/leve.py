"""Modo leve adaptativo: o Nexus se ajusta ao PC e ao monitor.

Sem exigir 4K nem monitor rápido: renderiza no tamanho real da janela
(teto 1600px de largura), anima a poucos FPS e pausa sem foco.
"""
import os

def qualidade(largura_janela, altura_janela, cpus=None):
    """Devolve dict com escala de render, FPS e passo de partículas."""
    cpus = cpus or (os.cpu_count() or 2)
    # render nunca maior que a janela, com teto pra não gastar memória
    escala = min(1.0, max(320, largura_janela) / 1920, max(200, altura_janela) / 1200)
    escala = min(escala, 1600 / 1920)
    fraco = cpus <= 2 or largura_janela < 1100
    return {
        "escala": round(escala, 3),
        "fps_entrada": 15 if fraco else 24,
        "pulso_ms": 400 if fraco else 250,
        "passo_particulas": 2 if fraco else 1,
        "fraco": fraco,
    }
