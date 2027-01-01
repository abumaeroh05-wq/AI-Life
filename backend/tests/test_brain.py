import numpy as np
from app.brain import TinyQBrain, ReplayMemory, Transition


def test_brain_outputs_action_values_and_trains():
    brain = TinyQBrain(26, 7, seed=1)
    state = np.zeros(26, dtype=np.float32)
    before = brain.predict(state).copy()
    memory = ReplayMemory()
    memory.add(Transition(state, 2, 1.0, np.ones(26, dtype=np.float32), False))
    loss = brain.learn(memory.sample(1))
    after = brain.predict(state)
    assert before.shape == (7,)
    assert loss >= 0
    assert np.isfinite(after).all()


def test_checkpoint_round_trip(tmp_path):
    brain = TinyQBrain(26, 7, seed=2)
    path = tmp_path / "brain.npz"
    brain.save(path)
    restored = TinyQBrain(26, 7, seed=99)
    assert restored.load(path)
    np.testing.assert_allclose(brain.predict(np.zeros(26)), restored.predict(np.zeros(26)))
