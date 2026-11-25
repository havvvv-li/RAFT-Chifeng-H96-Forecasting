"""WP14 engineering evaluation API for explicit, preconstructed development tensors."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from weather_model import cross_evaluate

def evaluate(checkpoints, model, ordinary, cold):
    return cross_evaluate(checkpoints, model, {'Ordinary Val': ordinary, 'Cold-Val': cold})

if __name__=='__main__':
    raise SystemExit('Preparation only. Use the synthetic tests to run this evaluator.')

