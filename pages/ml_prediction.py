"""
pages/ml_prediction.py
Machine Learning page — train model & predict complaint priority.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.figure_factory as ff
import numpy as np
from utils.data_loader import get_unique_categories, get_unique_areas


# Lazy imports to avoid slow startup
def _import_ml():
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from ml.train_model import train
    from ml.predict import predict_priority, model_is_trained, get_model_meta
    return train, predict_priority, model_is_trained, get_model_meta


def show():
    st.markdown("## 🤖 ML Priority Prediction")
    st.markdown(
        "Train a machine learning model on the complaint dataset to predict "
        "complaint priority from category, area, and description."
    )
    st.divider()

    train_fn, predict_fn, is_trained_fn, get_meta_fn = _import_ml()

    tab_train, tab_predict = st.tabs(["🏋️ Train Model", "🔮 Predict Priority"])

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 1: TRAINING
    # ══════════════════════════════════════════════════════════════════════════
    with tab_train:
        st.markdown("### ⚙️ Model Configuration")

        col_m, col_info = st.columns([1, 2])
        with col_m:
            model_name = st.selectbox(
                "Select Algorithm",
                ["Random Forest", "Logistic Regression", "Naive Bayes"],
                key="ml_model",
            )
        with col_info:
            model_desc = {
                "Random Forest":       "🌲 Ensemble of decision trees. Handles non-linear patterns well. Best for this task.",
                "Logistic Regression": "📈 Linear classifier. Fast, interpretable, good baseline.",
                "Naive Bayes":         "📊 Probabilistic classifier. Excellent for text. Very fast to train.",
            }
            st.info(model_desc.get(model_name, ""))

        st.markdown("#### 📋 Training Pipeline")
        steps = [
            "1. Load complaints.csv",
            "2. Combine category + area + description into text features",
            "3. TF-IDF vectorisation (max 500 features, 1–2 n-grams)",
            "4. 80/20 train-test split (stratified)",
            "5. Train selected model",
            "6. Evaluate on test set",
            "7. Save model → models/priority_model.pkl",
            "8. Save vectorizer → models/vectorizer.pkl",
        ]
        for s in steps:
            st.markdown(f"  - {s}")

        if st.button("🚀 Train Model", type="primary", use_container_width=True, key="ml_train_btn"):
            with st.spinner(f"Training {model_name}… this may take a moment."):
                try:
                    results = train_fn(model_name)
                    st.success(f"✅ Training complete! Accuracy: **{results['accuracy']:.4f}** ({results['accuracy']*100:.1f}%)")

                    # Metrics table
                    st.markdown("#### 📊 Classification Report")
                    report = results["report"]
                    rows = []
                    for cls in results["classes"]:
                        if cls in report:
                            r = report[cls]
                            rows.append({
                                "Class":     cls,
                                "Precision": f"{r['precision']:.3f}",
                                "Recall":    f"{r['recall']:.3f}",
                                "F1-Score":  f"{r['f1-score']:.3f}",
                                "Support":   int(r['support']),
                            })
                    if rows:
                        st.dataframe(pd.DataFrame(rows), use_container_width=True)

                    # Confusion matrix
                    st.markdown("#### 🔀 Confusion Matrix")
                    cm = results["cm"]
                    classes = results["classes"]
                    fig_cm = px.imshow(
                        cm,
                        x=classes, y=classes,
                        labels=dict(x="Predicted", y="Actual", color="Count"),
                        color_continuous_scale="Blues",
                        text_auto=True,
                        title="Confusion Matrix",
                        template="plotly_dark",
                    )
                    st.plotly_chart(fig_cm, use_container_width=True)

                except FileNotFoundError as e:
                    st.error(f"❌ {e}")
                except Exception as e:
                    st.error(f"❌ Training failed: {e}")

        # Show current model info
        if is_trained_fn():
            meta = get_meta_fn()
            st.divider()
            st.markdown("#### ℹ️ Current Saved Model")
            m1, m2 = st.columns(2)
            m1.metric("Algorithm", meta.get("model_name", "Unknown"))
            m2.metric("Accuracy",  f"{meta.get('accuracy', 0):.4f}")

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 2: PREDICTION
    # ══════════════════════════════════════════════════════════════════════════
    with tab_predict:
        st.markdown("### 🔮 Predict Complaint Priority")

        if not is_trained_fn():
            st.warning("⚠️ No trained model found. Please train a model first (Train Model tab).")
            return

        meta = get_meta_fn()
        st.info(f"Using: **{meta.get('model_name','Unknown')}** | Accuracy: **{meta.get('accuracy',0):.4f}**")

        col_p1, col_p2 = st.columns(2)
        with col_p1:
            pred_category = st.selectbox("Category", get_unique_categories(), key="pred_cat")
            pred_area     = st.selectbox("Area",     get_unique_areas(),      key="pred_area")
        with col_p2:
            pred_desc = st.text_area(
                "Description",
                placeholder="Describe the complaint…",
                height=120,
                key="pred_desc",
            )

        if st.button("🔮 Predict Priority", type="primary", use_container_width=True, key="pred_btn"):
            if not pred_desc.strip():
                st.warning("Please enter a description.")
            else:
                try:
                    result = predict_fn(pred_category, pred_area, pred_desc)
                    priority = result["priority"]

                    color_map = {"High": "🔴", "Medium": "🟠", "Low": "🟢"}
                    emoji = color_map.get(priority, "⚪")

                    st.markdown(f"### Predicted Priority: {emoji} **{priority}**")
                    st.divider()

                    # Probability bar chart
                    probs = result.get("probabilities", {})
                    if probs:
                        prob_df = pd.DataFrame(
                            list(probs.items()), columns=["Priority", "Probability"]
                        ).sort_values("Probability", ascending=False)

                        fig_prob = px.bar(
                            prob_df, x="Priority", y="Probability",
                            color="Priority",
                            color_discrete_map={"High": "#e74c3c", "Medium": "#e67e22", "Low": "#27ae60"},
                            title="Prediction Confidence",
                            template="plotly_dark",
                            text=prob_df["Probability"].map(lambda p: f"{p:.1%}"),
                            range_y=[0, 1],
                        )
                        fig_prob.update_traces(textposition="outside")
                        st.plotly_chart(fig_prob, use_container_width=True)

                except Exception as e:
                    st.error(f"❌ Prediction failed: {e}")
