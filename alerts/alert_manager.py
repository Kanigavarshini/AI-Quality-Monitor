import pandas as pd

QUALITY_THRESHOLD = 0.60
HALLUCINATION_THRESHOLD = 0.20
LATENCY_THRESHOLD_MS = 5000

COLUMNS = ["Type", "Severity", "Request", "Model", "Message"]


def _build(frame, alert_type, severity, message):
    if frame.empty:
        return pd.DataFrame(columns=COLUMNS)
    return pd.DataFrame(
        {
            "Type": alert_type,
            "Severity": severity,
            "Request": frame["request_id"].values,
            "Model": frame["model"].values,
            "Message": message,
        }
    )


def generate_alerts(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=COLUMNS)

    ok = df[df["success"] == True]  # noqa: E712
    failed = df[df["success"] == False]  # noqa: E712

    frames = [
        _build(failed, "Failure", "HIGH", "Request failed"),
        _build(
            ok[ok["quality_score"] < QUALITY_THRESHOLD],
            "Quality", "HIGH", f"Quality score below {QUALITY_THRESHOLD}",
        ),
        _build(
            ok[ok["hallucination"] > HALLUCINATION_THRESHOLD],
            "Hallucination", "HIGH", f"Hallucination score above {HALLUCINATION_THRESHOLD}",
        ),
        _build(
            df[df["latency_ms"] > LATENCY_THRESHOLD_MS],
            "Latency", "MEDIUM", "Latency above 5 seconds",
        ),
    ]
    return pd.concat(frames, ignore_index=True)