import numpy as np
from app.store import MemoryStore


def test_transition_memory_survives_store_recreation(tmp_path):
    path = tmp_path / "memory.sqlite3"
    store = MemoryStore(path)
    state = np.linspace(0, 1, 26, dtype=np.float32)
    next_state = np.linspace(1, 0, 26, dtype=np.float32)
    store.remember_transition(state, 3, 0.75, next_state, False)
    reopened = MemoryStore(path)
    saved = reopened.load_transitions()
    assert len(saved) == 1
    np.testing.assert_allclose(saved[0]["state"], state)
    np.testing.assert_allclose(saved[0]["next_state"], next_state)
    assert saved[0]["action"] == 3
    assert saved[0]["reward"] == 0.75
    assert saved[0]["done"] is False
    assert reopened.stats()["stored_transitions"] == 1


def test_transition_memory_keeps_only_recent_capacity(tmp_path):
    store = MemoryStore(tmp_path / "memory.sqlite3")
    state = np.zeros(26, dtype=np.float32)
    for i in range(4):
        store.remember_transition(state, i % 7, float(i), state, False, capacity=2)
    saved = store.load_transitions(limit=10)
    assert [item["reward"] for item in saved] == [2.0, 3.0]
