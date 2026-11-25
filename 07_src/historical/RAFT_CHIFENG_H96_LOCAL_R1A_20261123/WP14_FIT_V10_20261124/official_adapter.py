"""Load the pinned RAFT reference with a local shape guard."""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from types import ModuleType

PIN = "cd5b4c7d269a3682aaa630cef7ed5bbb8aa6dac7c812687655b227ff33b60434"

@lru_cache(maxsize=1)
def pinned_class():
    path = Path(__file__).resolve().parent / "official_reference" / "Retrieval.py"
    payload = path.read_bytes()
    if sha256(payload).hexdigest() != PIN:
        raise ValueError("Pinned Retrieval.py hash differs")
    source = payload.decode("utf-8")
    original = "assert(seq_len == self.seq_len, channels == self.channels)"
    replacement = "if seq_len != self.seq_len or channels != self.channels: raise ValueError('RAFT Query length or channel count differs')"
    if source.count(original) != 1:
        raise ValueError("Unexpected shape assertion source")
    module = ModuleType("wp14_pinned_raft_retrieval")
    module.__file__ = str(path)
    exec(compile(source.replace(original, replacement, 1), str(path), "exec"), module.__dict__)
    return module.RetrievalTool
