"""Configuração central do projeto: caminhos e parâmetros fixos."""
import math
from pathlib import Path

# Raiz do projeto = pasta acima de src/ (este arquivo fica em src/config.py)
ROOT = Path(__file__).resolve().parent.parent

# Imagens originais do Kaggle: data/raw/{train,val,test}/{NORMAL,PNEUMONIA}/
DATA_DIR = ROOT / "data" / "raw"

# Tudo que o código gera (resumos, features, tabelas, figuras) vai aqui
RESULTS_DIR = ROOT / "results"

SPLITS = ("train", "val", "test")
CLASSES = ("NORMAL", "PNEUMONIA")
IMAGE_EXTENSIONS = {".jpeg", ".jpg", ".png"}

# Semente única, para o projeto ser reprodutível
RANDOM_SEED = 42

# Pré-processamento (3.2)
IMG_SIZE = 256
CLAHE_CLIP = 2.0
CLAHE_GRID = (8, 8)

# Características (3.3)
GLCM_LEVELS = 32
GLCM_DISTANCES = [1]
GLCM_ANGLES = [0, math.pi / 4, math.pi / 2, 3 * math.pi / 4]  # 0, 45, 90, 135 graus
GLCM_PROPS = ["contrast", "dissimilarity", "homogeneity", "energy", "correlation"]
LBP_P = 8
LBP_R = 1

FEATURES_DIR = RESULTS_DIR / "features"

CV_FOLDS = 5
CV_DIR = RESULTS_DIR / "cv"