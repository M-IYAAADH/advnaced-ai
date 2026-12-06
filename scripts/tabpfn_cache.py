"""MF-110: TabPFN scores, cached so the notebook reruns for anyone without a TabPFN licence token.

Model: TabPFN v2, the version published in Hollmann et al. (2025, Nature), package tabpfn 10.3.0. TabPFN may download its weights only after a one-time licence acceptance (TABPFN_TOKEN).
Each call is keyed by a hash of its exact training rows, labels and test rows. A key already in
derived/tabpfn_scores.json is read back; a new key is computed with TabPFN (needs the token) and added. The cached
values are TabPFN's own outputs from the run with seed 0, not edited or approximated.
"""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

CACHE = Path(__file__).resolve().parents[1] / "derived/tabpfn_scores.json"
SEED = 0
_store = json.loads(CACHE.read_text()) if CACHE.exists() else {}


def key(train_X, train_y, test_X):
    h = hashlib.sha256()
    for part in (train_X, train_y, test_X):
        h.update(pd.util.hash_pandas_object(part, index=True).to_numpy().tobytes())
    return h.hexdigest()


def scores(train_X, train_y, test_X):
    """Probability of a reported flood for each test row; TabPFN does its own scaling, so no scaler is fitted."""
    k = key(train_X, train_y, test_X)
    if k not in _store:
        try:
            from tabpfn import TabPFNClassifier
            from tabpfn.constants import ModelVersion
            # ignore_pretraining_limits: Part B trains on >1000 days on CPU (v2 was pretrained on up to 10,000 rows)
            m = TabPFNClassifier.create_default_for_version(
                ModelVersion.V2, random_state=SEED, device="cpu", ignore_pretraining_limits=True)
            m.fit(train_X.to_numpy(), train_y.to_numpy().astype(int))
        except Exception as e:
            raise RuntimeError("TabPFN score not in derived/tabpfn_scores.json and TabPFN could not run. Set TABPFN_TOKEN "
                               "(free licence at https://ux.priorlabs.ai) or restore the cache file from the repo.") from e
        _store[k] = m.predict_proba(test_X.to_numpy())[:, 1].tolist()
        CACHE.write_text(json.dumps(_store))
    s = np.array(_store[k])
    assert len(s) == len(test_X)
    return s
