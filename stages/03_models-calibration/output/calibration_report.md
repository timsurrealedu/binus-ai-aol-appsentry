{
  "nbformat": 4,
  "nbformat_minor": 5,
  "metadata": {
    "jupytext": {
      "notebook_metadata_filter": "-all",
      "cell_metadata_filter": "-all",
      "text_representation": {
        "extension": ".md",
        "format_name": "markdown"
      }
    },
    "kernelspec": {
      "name": "python3",
      "language": "python",
      "display_name": "Python 3 (ipykernel)"
    }
  },
  "cells": [
    {
      "id": "e338867d",
      "cell_type": "markdown",
      "source": "# Stage 03 Calibration & Tuning Report\n\n- **Model:** `LightGBM-EMBER2024-stage_b_500k` (`best_iteration=875`)\n- **Artifact Size:** `12.07 MB` (< 30 MB limit)\n- **Validation Accuracy (@0.50):** `0.9776`\n- **Validation ROC-AUC:** `0.9976`\n- **Calibrated Risk Bands (Validation Weeks 45-52):**\n  - *Risiko Rendah*: `p < 0.45`\n  - *Risiko Sedang*: `0.45 <= p < 0.50`\n  - *Risiko Tinggi*: `p >= 0.50`\n- **Native TreeSHAP (`pred_contrib=True`):** Verified exact additivity on 32 validation samples (`shape=(32, 2569)`).",
      "metadata": {}
    }
  ]
}