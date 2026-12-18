"""Pré-processamento único (3.2): cinza -> 256x256 -> CLAHE. Usado no 02 e no 05."""
import cv2

import config


def load_resized(path):
    """Lê em escala de cinza e redimensiona (sem CLAHE)."""
    img = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise IOError(f"Não foi possível ler a imagem: {path}")
    return cv2.resize(img, (config.IMG_SIZE, config.IMG_SIZE), interpolation=cv2.INTER_AREA)


def preprocess(path):
    img = load_resized(path)
    clahe = cv2.createCLAHE(clipLimit=config.CLAHE_CLIP, tileGridSize=config.CLAHE_GRID)
    return clahe.apply(img)