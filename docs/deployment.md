# Deployment

Three deployment targets, each independent. Start with HF Space — it's the only one needed for the
public artifact.

## Hugging Face Space (primary public demo)

A Gradio app under [../space/](../space/) that loads the registered model and produces forecasts on
demand. Free CPU tier is sufficient.

```bash
just publish-space   # pushes ./space/ to huggingface.co/spaces/<you>/caiso-forecast
```

The Space is the public-facing artifact. URL goes in the README, dataset card, and your CV.

## Hugging Face Dataset (the cleaned parquet)

```bash
just publish-dataset   # pushes data/raw/ as a Dataset
```

Conventions:

- Dataset name: `<you>/caiso-load-2022-2024` (year range in name)
- Dataset card cites the predecessors listed in [../paper/methods.md](../paper/methods.md)
- License: ODC-By 1.0 (EIA data is public domain, weather is CC-BY)

## Hugging Face Model (optional)

```bash
just publish-model
```

Less impact than the Space and Dataset. Useful only if someone wants `from_pretrained` access to
the boosters directly.

## AWS (production-grade serving, optional)

For the production-realism story:

| Component | AWS service |
|---|---|
| Model artifact storage | S3 |
| Inference | Lambda + ONNX export (free tier) OR SageMaker Serverless |
| Endpoint auth | API Gateway + API key |
| Predictions log | DynamoDB |
| Monitoring dashboard | CloudWatch + custom metric `caiso.forecast.mape` |
| Cron | EventBridge → Lambda (hourly) |

This is out of scope for the v1 portfolio artifact but matches the parent ml.school template if you
want to extend it.

## MLflow tracking

Local during development (`just mlflow`, UI at http://localhost:5000).

Remote (optional) — mirror the ml.school setup with MLflow on EC2 backed by RDS Postgres.
