"""Synthetic paired checkpoint evaluation with the same authorization gate."""
from src.runner import report_checkpoint, require_preparation_scope


def evaluate_synthetic(run, device="cpu", *, scope="synthetic", authorization_file=None):
    require_preparation_scope(scope, authorization_file)
    return {slot: report_checkpoint(run, slot, device) for slot in ("O", "C", "final")}

