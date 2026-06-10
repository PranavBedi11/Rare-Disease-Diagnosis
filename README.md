# Phenotype Ranking Demo

This project centers on a Jupyter notebook (`orphanet_ranker.ipynb`) that walks through
building a simple disease–phenotype ranking pipeline. The notebook is structured
into discrete blocks; the most critical blocks receive longer explanations below
to clarify their role in the workflow. A lightweight symptom normalizer
(`slm_normalizer.py`) and companion notebook (`slm_normalizer.ipynb`) demonstrate
preprocessing and mapping of free‑text symptom mentions.

## Installation

1. **(Recommended) Isolate dependencies with a virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Linux/macOS
   .venv\Scripts\activate     # On Windows
   ```
2. **Install required packages**
   ```bash
   pip install -r requirements.txt
   ```

## Running the Notebook

Launch Jupyter and open the ranking notebook or the normalizer demo:

```bash
jupyter lab orphanet_ranker.ipynb   # ranking workflow
# or
jupyter lab slm_normalizer.ipynb    # symptom normalizer demo
```

## Notebook Overview

1. **Configuration and Imports** – sets random seeds, defines constants, and
   loads essential libraries. This block is brief but necessary to make the rest
   of the notebook reproducible.
2. **Loading Disease and Phenotype Data** – pulls disorder descriptions and HPO
   terms from source files and merges them into tidy DataFrames. Because data
   preparation underpins all later steps, this section provides detailed commentary
   on file formats and cleaning steps.
3. **TF‑IDF Feature Construction** – converts phenotype text into sparse vectors
   using TF‑IDF weighting. The block explains normalization choices and the
   rationale for IDF statistics, as these features drive retrieval quality.
4. **Candidate Retrieval with Nearest Neighbors** – builds a cosine‑similarity
   index to quickly retrieve candidate diseases for a query. This section briefly
   describes the indexing strategy.
5. **Feature Engineering for Ranking** – derives overlap metrics and diagnostic
   flags to enrich candidate comparisons. Moderate explanation highlights why each
   feature may help discriminate true matches.
6. **Training the Ranker** – trains a learning‑to‑rank model (LightGBM or
   XGBoost) on the engineered features. As the core predictive block, it includes
   an extended walkthrough of hyperparameters, training groups, and evaluation.
7. **Saving Artifacts** – persists the trained model and auxiliary mappings for
   future inference. Only a short note is needed here.
8. **Inference Helpers** – provides convenience functions to reload artifacts and
   produce ranked differentials for new HPO queries. This block documents input
   expectations and output formats.
9. **Evaluation and Accuracy Snapshot** – runs smoke tests and prints summary
   metrics for different symptom counts. The explanation is concise since it is
   auxiliary to the main workflow.

With the environment prepared and the notebook open, execute cells sequentially
to reproduce the demo and explore how each block contributes to phenotype-based
disease ranking.
