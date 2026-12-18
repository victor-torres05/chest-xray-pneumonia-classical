"""Figura 1 (3.2): original, cinza 256x256 e CLAHE, para uma imagem normal e uma com pneumonia."""
from pathlib import Path

import cv2
import matplotlib
matplotlib.use("Agg")  # só salva arquivo, sem abrir janela
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import config
from patient_ids import parse_patient
from preprocessing import load_resized, preprocess

# Sorteio: 1 imagem por classe, só do treino, sobre a lista ordenada, com a semente do projeto
df = pd.read_csv(config.FEATURES_DIR / "features.csv")
train = df[df["split"] == "train"]
rng = np.random.default_rng(config.RANDOM_SEED)
chosen = {}
for label, cls in ((0, "NORMAL"), (1, "PNEUMONIA")):
    paths = sorted(train.loc[train["label"] == label, "path"])
    chosen[cls] = paths[rng.integers(len(paths))]

colunas = []  # uma lista [original, cinza 256x256, CLAHE] por classe
for cls in ("NORMAL", "PNEUMONIA"):
    full = config.DATA_DIR / chosen[cls]
    orig = cv2.imread(str(full), cv2.IMREAD_UNCHANGED)
    h, w = orig.shape[:2]
    canais = 1 if orig.ndim == 2 else orig.shape[2]
    if orig.ndim == 3:
        orig = cv2.cvtColor(orig, cv2.COLOR_BGR2RGB)  # o OpenCV lê em BGR; o matplotlib espera RGB
    colunas.append([orig, load_resized(full), preprocess(full)])
    subtipo = parse_patient(Path(chosen[cls]).name, cls)[1]
    print(f"{cls}: {chosen[cls]} | original {h}x{w}, {canais} canal(is) | subtipo: {subtipo}")

titulos = ["Original", "Cinza 256 × 256", "CLAHE"]
linhas = ["Normal", "Pneumonia"]


def milhar(n):
    """Formata inteiro com ponto de milhar (1415 -> 1.415)."""
    return f"{n:,}".replace(",", ".")


def desenhar(escala, dpi, arquivo):
    """Desenha a Figura 1. escala=1 é o tamanho do relatório (8,5 x 6 cm)."""
    fig, axes = plt.subplots(2, 3, figsize=(8.5 * escala / 2.54, 6 * escala / 2.54))
    for r in range(2):        # r = classe (0 normal, 1 pneumonia)
        for c in range(3):    # c = etapa (0 original, 1 cinza, 2 CLAHE)
            ax = axes[r, c]
            img = colunas[r][c]
            alt, larg = img.shape[:2]  # tamanho real da imagem exibida neste painel
            ax.imshow(img, cmap="gray", vmin=0, vmax=255)
            ax.set_xticks([])
            ax.set_yticks([])
            for lado in ax.spines.values():
                lado.set_visible(False)
            texto = f"({'abcdef'[r * 3 + c]})\n{milhar(larg)} × {milhar(alt)} px"
            ax.text(0.04, 0.96, texto, transform=ax.transAxes, va="top",
                    fontsize=6 * escala, color="white",
                    bbox=dict(facecolor="black", alpha=0.6, pad=escala, edgecolor="none"))
            if r == 0:
                ax.set_title(titulos[c], fontsize=7 * escala)
            if c == 0:
                ax.set_ylabel(linhas[r], fontsize=7 * escala)
    fig.tight_layout(pad=0.3 * escala)
    fig.savefig(arquivo, dpi=dpi)
    plt.close(fig)


saida = config.RESULTS_DIR / "figures"
saida.mkdir(parents=True, exist_ok=True)
desenhar(1, 300, saida / "figure1_preprocessing.png")           # relatório: 8,5 x 6 cm
desenhar(2.5, 200, saida / "figure1_preprocessing_slide.png")   # slide: 21,25 x 15 cm
print("Figuras salvas em", saida)