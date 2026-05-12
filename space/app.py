"""Gradio entrypoint for the HF Space.

Three panels:
1. Next-24h forecast chart with p10/p50/p90 bands.
2. Rolling 7-day MAPE: this model vs CAISO published forecast.
3. Drift indicator (PSI on weather + demand vs training distribution).
"""

from __future__ import annotations

import gradio as gr


def forecast_panel() -> str:
    return "Forecast chart — wire up after model is registered."


def baseline_comparison_panel() -> str:
    return "MAPE comparison — wire up after monitoring loop emits metrics."


def drift_panel() -> str:
    return "Drift indicator — wire up after monitoring computes PSI."


with gr.Blocks(title="CAISO Load Forecast") as demo:
    gr.Markdown(
        """
        # CAISO Load Forecast

        Probabilistic 24-hour-ahead electricity demand forecast for the California Independent
        System Operator, benchmarked live against CAISO's own published day-ahead forecast.

        [Code](https://github.com/TODO/caiso-forecast) ·
        [Dataset](https://huggingface.co/datasets/TODO/caiso-load-2022-2024) ·
        [Methods](https://github.com/TODO/caiso-forecast/blob/main/paper/methods.md)
        """,
    )

    with gr.Tab("Forecast"):
        gr.Markdown(forecast_panel())

    with gr.Tab("vs CAISO baseline"):
        gr.Markdown(baseline_comparison_panel())

    with gr.Tab("Drift"):
        gr.Markdown(drift_panel())


if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)  # noqa: S104
