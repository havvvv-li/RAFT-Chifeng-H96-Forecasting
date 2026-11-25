"""Post-hoc normalized/physical metrics on supplied development tensors."""
import torch

from .runner import metrics

DOMAINS = ("ordinary", "cold")
LABELS = ("ECF-B2", "GB/T 20484–2017")


def stratified_metrics(prediction, target, domain, per_day_labels):
    """Use supplied binary or unknown day labels independently per scheme."""
    if domain not in DOMAINS:
        raise ValueError("Only development evaluation is supported")
    if prediction.shape != target.shape or prediction.ndim != 3:
        raise ValueError("Expected matching [days, horizon, channels] tensors")
    grouped = {}
    for label in LABELS:
        values = per_day_labels[label]
        if len(values) != len(target) or any(v is not None and type(v) is not bool for v in values):
            raise ValueError("Expected one boolean or unknown label per target day")
        grouped[label] = {}
        for group, flag in (("positive", True), ("negative", False), ("unknown", None)):
            ids = [i for i, value in enumerate(values) if value is flag]
            grouped[label][group] = {"days": len(ids),
                                     "metrics": metrics(prediction[ids], target[ids]) if ids else None}
    return grouped


def retrieval_diagnostics(retrieved, periods):
    return {
        g: {"topm_pearson": score.detach().cpu().tolist(),
            "topm_indices": indices.detach().cpu().tolist(),
            "attention_weights": weight.detach().cpu().tolist(),
            "weighted_value_end_to_start": (value[:, -1] - value[:, 0]).detach().cpu().tolist()}
        for g, score, indices, weight, value in zip(
            periods, retrieved.scores, retrieved.indices, retrieved.weights, retrieved.trajectories)
    }

