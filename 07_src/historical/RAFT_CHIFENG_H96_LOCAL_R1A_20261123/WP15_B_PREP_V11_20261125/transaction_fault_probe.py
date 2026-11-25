"""Synthetic file-system crash probes for the inherited checkpoint transaction."""
from tempfile import TemporaryDirectory
from unittest.mock import patch
import torch
import campaign as c

with TemporaryDirectory() as td:
    base=c.Path(td)/'LAST.pt'
    c.atomic_save(base,{'model':{'x':torch.arange(3)},'epoch':1})
    original=c.digest(base)
    def failure(*a,**k):
        raise OSError('Synthetic serializer failure')
    with patch('torch.save',failure):
        try:c.atomic_save(base,{'epoch':2})
        except OSError:pass
        else:raise AssertionError('Failed save treated as committed')
    assert c.digest(base)==original
    assert len(list(c.Path(td).glob('LAST.pt.stage.*.quarantine')))==1
    assert c.completed(c.Path(td),{}) is None
print('PASS simulated crash preserves last committed checkpoint; failed staging is preserved.')
