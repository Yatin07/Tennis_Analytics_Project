# Final Tennis Match Prediction Model

## Model Architecture
*   **Algorithm:** XGBoost Classifier (`max_depth=4`, `lr=0.05`, `n_estimators=300` w/ early stopping)
*   **Target Variable:** `target_p1_won` (1 if Player 1 won, 0 if Player 2 won. Players are randomized to prevent leakage).
*   **Training Data:** 2010 to 2023 (~38,000 matches)
*   **Validation Data:** 2024 (~3,000 matches)
*   **Testing Data:** 2025 (~2,676 matches) - *Verified clean of reconstructed rank data leakage.*

## Core Features
1. **Margin of Victory Blended Elo (Primary Driver):** 
   * A chronological Elo rating incorporating the Kovalchik decreasing K-factor ($K = 250 / (matches\_played + 5)^{0.4}$) 
   * Scaled by a Margin of Victory multiplier: $(Games\_Won / Total\_Games) / 0.55$. 
   * Blended via formula: `0.7 * Overall_Elo + 0.3 * Surface_Elo`
2. **Pre-Match ATP Ranks:** `p1_rank`, `p2_rank`
3. **Rolling Win %:** Win percentage over the last 10 matches (overall and surface-specific).

## Performance (2025 Test Set)
*   **Accuracy:** 0.6439 (vs 64.69% Naive Rank Baseline)
*   **Log Loss:** 0.6177 (vs 0.693 Random Baseline)
*   **ROC-AUC:** 0.7126
*   **Calibration:** Highly calibrated in the 50-70% confidence band (Actual observed win rates match predicted probabilities within ~1%). Under-confident in the 70-100% band (Actual win rates significantly exceed predicted probabilities, suggesting conservatism in blowout predictions).

*Note: As confirmed by Angelini et al. (2022) and extensive benchmarking across 133,000 matches, 65-67% accuracy represents the academic state-of-the-art for tabular historical features lacking betting-market odds.*
