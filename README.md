# Chest X-ray Pneumonia Classification with Classical Texture Descriptors

*Reconhecimento de padrões em imagens radiográficas de tórax para triagem automatizada de pneumonia*

Undergraduate final project (Projeto Dirigido) at the Federal University of ABC (UFABC), Brazil.
Advisor: Prof. Dr. Francisco de Assis Zampirolli.

The project evaluates **how well can hand-crafted texture features and classical machine learning separate normal pediatric chest X-rays from X-rays with pneumonia?** Two texture descriptors (GLCM and LBP, alone and combined) feed two classifiers (SVM and Random Forest), giving six models. Models are chosen by patient-grouped cross-validation and evaluated once on the original test set, with patient-level bootstrap confidence intervals.

> **This is a study project, not a medical tool.** It was not validated on any other dataset and must not be used for diagnosis or triage.

## Results at a glance

- On the test set, the six models reached **AUC 0.81 to 0.88**, **sensitivity 0.86 to 0.91** and **specificity 0.50 to 0.65**.
- The model chosen by cross-validation was **SVM with combined GLCM + LBP features** (CV AUC 0.9658, test AUC 0.8350).
- The test AUC was **lower than the cross-validation AUC for every model**. The cause was not determined.
- Specificity was the weakest point: false positives outnumbered false negatives in all six models.
- Combining GLCM and LBP gave the highest AUC for both classifiers, but the 95% intervals overlap, so **the study cannot claim that combining descriptors improves the result**. The same holds for SVM versus Random Forest.

### Test set (624 images, 428 patients)

Pneumonia is the positive class. Default decision threshold, no tuning. Brackets are 95% confidence intervals from a patient-level bootstrap (1,000 resamples, seed 42).

| Model | Sensitivity | Specificity | AUC | Accuracy |
|---|---|---|---|---|
| RF-combined | 0.9103 (0.8866–0.9354) | 0.6068 (0.5410–0.6707) | 0.8752 (0.8484–0.9005) | 0.7965 |
| RF-LBP | 0.9128 (0.8844–0.9390) | 0.5812 (0.5164–0.6500) | 0.8541 (0.8240–0.8846) | 0.7885 |
| RF-GLCM | 0.8974 (0.8680–0.9251) | 0.4957 (0.4351–0.5628) | 0.8377 (0.8069–0.8661) | 0.7468 |
| **SVM-combined** (chosen) | 0.8974 (0.8689–0.9249) | 0.6538 (0.5942–0.7117) | 0.8350 (0.8001–0.8678) | 0.8061 |
| SVM-LBP | 0.8744 (0.8429–0.9038) | 0.6282 (0.5636–0.6942) | 0.8266 (0.7925–0.8609) | 0.7821 |
| SVM-GLCM | 0.8615 (0.8279–0.8942) | 0.6368 (0.5746–0.7018) | 0.8141 (0.7765–0.8473) | 0.7772 |

Accuracy is shown only as complementary information: 62.5% of the test images are pneumonia, so predicting "pneumonia" for everything would already score 0.625.

RF-combined has the highest test AUC, but SVM-combined stays as the chosen model: it was selected by cross-validation **before** looking at the test set, and changing the choice afterwards would make the test set stop being an independent evaluation.

![ROC curves of the six models on the test set](results/test/roc_curves.png)

*ROC curves on the test set (figure labels are in Portuguese: "Sensibilidade" = sensitivity, "1 − especificidade" = 1 − specificity).*

### Cross-validation (model selection)

Mean AUC ± standard deviation over 5 patient-grouped folds, with the best hyperparameters of each model:

| Model | Best hyperparameters | CV AUC |
|---|---|---|
| SVM-combined | C = 10, γ = 0.1 | 0.9658 ± 0.0049 |
| RF-combined | 500 trees, no depth limit | 0.9541 ± 0.0057 |
| SVM-LBP | C = 10, γ = 0.1 | 0.9512 ± 0.0030 |
| RF-LBP | 500 trees, no depth limit | 0.9483 ± 0.0049 |
| SVM-GLCM | C = 100, γ = 0.1 | 0.9424 ± 0.0042 |
| RF-GLCM | 500 trees, no depth limit | 0.9333 ± 0.0086 |

These values are the best of 16 (SVM) or 9 (RF) configurations per model, so they tend to be optimistic.

## Method

1. **Dataset check.** Counts, image formats and sizes, and patient IDs are verified from the file names. The dataset has no patient metadata, so the patient ID comes from the file name (`person{N}`, `IM-{N}`, `NORMAL2-IM-{N}`). 4,097 distinct IDs were found and none is shared between the train, validation and test folders.
2. **Preprocessing.** Convert to grayscale (283 of the 5,856 images have 3 channels), resize to 256 × 256 with area interpolation (OpenCV, aspect ratio not preserved), then apply CLAHE (clip limit 2.0, 8 × 8 tiles). No lung segmentation.
3. **Feature extraction** (scikit-image, whole image):
   - **GLCM:** 32 gray levels, distance 1, angles 0°, 45°, 90°, 135°. Five properties (contrast, dissimilarity, homogeneity, energy, correlation), each averaged over the four angles → **5 features**.
   - **LBP:** uniform, rotation-invariant, 8 neighbors, radius 1, normalized 10-bin histogram → **10 features**.
   - **Combined:** the two vectors concatenated → **15 features**.
4. **Classifiers** (scikit-learn), each on the three feature sets (6 models):
   - **SVM** with RBF kernel and standardized features. Grid: C ∈ {0.1, 1, 10, 100}, γ ∈ {0.001, 0.01, 0.1, 1}.
   - **Random Forest** with 100, 300 or 500 trees and maximum depth 5, 10 or none.
   - Class weights inversely proportional to class frequency. No resampling.
5. **Model selection.** `StratifiedGroupKFold` with 5 folds on train + validation merged (5,232 images, 3,669 patients), grouped by patient. The configuration with the highest mean AUC is kept.
6. **Final test.** Each model is retrained on all 5,232 images and evaluated **once** on the original test set (624 images). Confidence intervals come from a bootstrap that resamples patients (each drawn patient brings all of their images).

![Preprocessing steps on a normal X-ray and a pneumonia X-ray](results/figures/figure1_preprocessing.png)

*Preprocessing on a normal X-ray and a pneumonia X-ray: original, grayscale 256 × 256, and after CLAHE.*

![Gray-level histogram and CLAHE](results/figures/histogram_clahe.png)

*Gray-level histogram of an example image before and after CLAHE (`src/07_clahe_histogram.py`). CLAHE spreads the pixel values over a wider range of gray levels. Labels are in Portuguese: "Número de pixels" = number of pixels, "Tom de cinza" = gray level.*

## Limitations

- Images are resized to 256 × 256 without keeping the aspect ratio, and no lung segmentation is done, so features include regions outside the lungs.
- CLAHE, GLCM and LBP parameters were not tuned, and the hyperparameter grid is fixed. Some best values sit on the grid edge (RF with 500 trees and no depth limit, SVM-GLCM with C = 100).
- The default decision threshold was used. Another threshold would trade sensitivity for specificity differently.
- The test set has only 234 normal images, so specificity intervals are wide (12 to 13 percentage points).
- Model comparison is descriptive, with no formal statistical test.
- One center, children aged 1 to 5 years only. Results should not be extended to adults.
- Patient IDs were inferred from file names.
- Good AUC shows that the classes were separated, not why. The separation may come from lung texture or from image differences unrelated to the disease, such as overall contrast.

## Repository structure

```
.
├── src/
│   ├── config.py                # shared settings
│   ├── patient_ids.py           # patient ID from file name
│   ├── preprocessing.py         # grayscale, resize, CLAHE
│   ├── 01_verify_dataset.py
│   ├── 02_extract_features.py
│   ├── 03_cross_validation.py
│   ├── 03b_grid_search.py
│   ├── 04_final_test.py
│   ├── 05_preprocessing_figure.py
│   ├── 06_feature_analysis.py
│   └── 07_clahe_histogram.py
├── results/
│   ├── dataset_verification.txt
│   ├── cv/                      # folds, grid search results, CV summary
│   ├── figures/                 # figure1_preprocessing.png, histogram_clahe.png
│   └── test/                    # test metrics, confusion matrices, predictions, ROC curves
├── docs/
│   ├── project_state.md
│   └── references.txt
├── requirements.txt
└── README.md
```

`data/` and `results/features/` are not versioned (see `.gitignore`).

## How to reproduce

1. **Get the data.** Download *Chest X-Ray Images (Pneumonia)* from [Kaggle](https://www.kaggle.com/datasets/paultimothymooney/chest-xray-pneumonia) and place the `train`, `val` and `test` folders under `data/raw/`.
2. **Create an environment and install dependencies.**
   ```bash
   python -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. **Run the scripts in order** from the repository root:
   ```bash
   python src/01_verify_dataset.py
   python src/02_extract_features.py
   python src/03_cross_validation.py
   python src/03b_grid_search.py
   python src/04_final_test.py
   ```
   Scripts `05` to `07` generate the figures and the feature analysis.

The random seed is fixed at 42.

## Report

The full report (in Portuguese) is in [`docs/`](docs/).

## Data and references

- Mooney, P. *Chest X-ray images (pneumonia)*. Kaggle, 2018. https://www.kaggle.com/datasets/paultimothymooney/chest-xray-pneumonia
- Kermany, D. S. et al. Identifying medical diagnoses and treatable diseases by image-based deep learning. *Cell*, 172(5), 1122–1131.e9, 2018. DOI: 10.1016/j.cell.2018.02.010
- Kermany, D.; Zhang, K.; Goldbaum, M. *Labeled optical coherence tomography (OCT) and chest X-ray images for classification*, version 2. Mendeley Data, 2018. DOI: 10.17632/rscbjbr9sj.2

The dataset is not redistributed here. Please follow the terms of the original sources.

The complete reference list is in the report.