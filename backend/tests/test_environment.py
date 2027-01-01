from app.environment import HomeEnvironment


def test_environment_has_numeric_observation_and_steps():
    world = HomeEnvironment()
    obs = world.observe()
    assert obs.shape == (26,)
    reward, done, detail = world.step(0)
    assert isinstance(reward, float)
    assert done is False
    assert detail["action"] == "wait"


def test_environment_snapshot_restores_learning_world_state():
    original = HomeEnvironment()
    original.step(4)
    original.step(1)
    snapshot = original.snapshot()
    restored = HomeEnvironment()
    restored.restore(snapshot)
    assert restored.ticks == original.ticks
    assert restored.agent_x == original.agent_x
    assert restored.agent_z == original.agent_z
    assert restored.last_action == original.last_action
