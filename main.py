"""
Urban Flood Nowcasting Assistant — Main Pipeline
===================================================
Runs the complete pipeline:
  1. Generate synthetic dataset
  2. Preprocess and engineer features
  3. Train all models
  4. Evaluate and compare
  5. Generate visualizations
"""

import os
import sys
import time
import joblib

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.data_generation import generate_dataset
from src.preprocessing import preprocess_pipeline
from src.models.baseline import get_baseline_models
from src.models.ensemble import get_ensemble_models
from src.models.neural_net import get_neural_models
from src.evaluation import (
    evaluate_all_models, create_comparison_table,
    get_feature_importance, save_results
)
from src.visualization import generate_all_visualizations


def main():
    """Run the complete Urban Flood Nowcasting pipeline."""
    total_start = time.time()

    print("\n" + "🌊" * 30)
    print("  URBAN FLOOD NOWCASTING ASSISTANT (P06)")
    print("  CSE276 — AI Foundations CA1 Project")
    print("🌊" * 30 + "\n")

    # ── Step 1: Generate Synthetic Data ──────────────────────────
    terrain, events, dataset = generate_dataset(
        grid_size=50,
        n_events=200,
        seed=42,
        output_dir='data/raw'
    )

    # ── Step 2: Preprocess ───────────────────────────────────────
    X_train, X_test, y_train, y_test, scaler, feature_cols = preprocess_pipeline(
        data_path='data/raw/flood_dataset.csv',
        target='is_flooded',
        output_dir='data/processed',
        test_size=0.2,
        random_state=42
    )

    # ── Step 3: Train All Models ─────────────────────────────────
    print("\n" + "=" * 60)
    print("MODEL TRAINING")
    print("=" * 60)

    all_models = {}

    print("\n── Baseline Models ──")
    all_models.update(get_baseline_models(X_train, y_train))

    print("\n── Ensemble Models ──")
    all_models.update(get_ensemble_models(X_train, y_train))

    print("\n── Neural Network Models ──")
    all_models.update(get_neural_models(X_train, y_train))

    print(f"\n✅ {len(all_models)} models trained successfully")

    # Save models
    os.makedirs('results/models', exist_ok=True)
    for name, model in all_models.items():
        safe_name = name.lower().replace(' ', '_')
        joblib.dump(model, f'results/models/{safe_name}.joblib')
    print("   Models saved to results/models/")

    # ── Step 4: Evaluate & Compare ───────────────────────────────
    results = evaluate_all_models(all_models, X_test, y_test)
    comparison_df = create_comparison_table(results)
    importances = get_feature_importance(all_models, feature_cols)
    save_results(results, comparison_df, output_dir='results')

    # ── Step 5: Visualizations ───────────────────────────────────
    generate_all_visualizations(
        dataset=dataset,
        models=all_models,
        results=results,
        importances=importances,
        comparison_df=comparison_df,
        X_test=X_test,
        y_test=y_test,
        output_dir='results/figures'
    )

    # ── Summary ──────────────────────────────────────────────────
    total_elapsed = time.time() - total_start

    print("\n" + "🌊" * 30)
    print("  PIPELINE COMPLETE")
    print("🌊" * 30)
    print(f"\n  ⏱  Total time: {total_elapsed:.1f}s")
    print(f"  📊 Models trained: {len(all_models)}")
    print(f"  📁 Results saved to: results/")
    print(f"  🖼  Figures saved to: results/figures/")
    print(f"\n  🚀 Launch dashboard: streamlit run app/dashboard.py")
    print()

    # Print best model
    best = max(results.items(), key=lambda x: x[1]['f1_weighted'])
    print(f"  🏆 Best Model: {best[0]}")
    print(f"     F1 (weighted): {best[1]['f1_weighted']:.4f}")
    print(f"     Accuracy:      {best[1]['accuracy']:.4f}")
    if best[1]['roc_auc']:
        print(f"     ROC-AUC:       {best[1]['roc_auc']:.4f}")
    print()


if __name__ == '__main__':
    main()


