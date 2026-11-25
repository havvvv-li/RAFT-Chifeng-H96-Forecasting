"""One-period direct retrieval reference, with no learned parameters."""
import torch

from .raft import MemoryBank
from .runner import metrics


def predict(bank, query, m, starts=None):
    if not isinstance(bank, MemoryBank) or bank.periods != (1,) or not bank.offset:
        raise ValueError("R2-C requires an offset-enabled period-1 Train bank")
    nearest = bank.retrieve(query, m, starts)
    return nearest.trajectories[0] + query[:, -1:].detach(), nearest


@torch.no_grad()
def evaluate(bank, query, y, m, domain, scaler):
    if domain not in ("ordinary", "cold"):
        raise ValueError("Only development evaluation is available")
    prediction, retrieval = predict(bank, query, m)
    if prediction.shape != y.shape:
        raise ValueError("R2-C expects an aligned H96 target")
    pred, target = prediction.cpu(), y.cpu()
    return {"normalized_mse": float((pred - target).square().mean()),
            **metrics(torch.from_numpy(scaler.inverse(pred.numpy())),
                      torch.from_numpy(scaler.inverse(target.numpy())))}, retrieval

