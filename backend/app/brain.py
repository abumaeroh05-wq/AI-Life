"""A tiny neural Q-learning brain implemented with NumPy only.

This is deliberately small and interpretable. It is not a pretrained model and
has no language-model or hosted API dependency.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from pathlib import Path
import random
from typing import Deque

import numpy as np


@dataclass
class Transition:
    state: np.ndarray
    action: int
    reward: float
    next_state: np.ndarray
    done: bool


class ReplayMemory:
    def __init__(self, capacity: int = 5_000) -> None:
        self.items: Deque[Transition] = deque(maxlen=capacity)

    def add(self, item: Transition) -> None:
        self.items.append(item)

    def sample(self, count: int) -> list[Transition]:
        return random.sample(list(self.items), min(count, len(self.items)))

    def __len__(self) -> int:
        return len(self.items)


class TinyQBrain:
    """Two-layer neural network trained from scratch with replay-based Q-learning."""

    def __init__(self, input_size: int, action_size: int, hidden_size: int = 48,
                 learning_rate: float = 0.001, gamma: float = 0.94,
                 epsilon: float = 1.0, epsilon_min: float = 0.06,
                 epsilon_decay: float = 0.9995, seed: int = 7) -> None:
        self.input_size = input_size
        self.action_size = action_size
        self.hidden_size = hidden_size
        self.learning_rate = learning_rate
        self.gamma = gamma
        self.epsilon = epsilon
        self.epsilon_min = epsilon_min
        self.epsilon_decay = epsilon_decay
        rng = np.random.default_rng(seed)
        self.w1 = rng.normal(0, np.sqrt(2 / input_size), (input_size, hidden_size)).astype(np.float32)
        self.b1 = np.zeros(hidden_size, dtype=np.float32)
        self.w2 = rng.normal(0, np.sqrt(2 / hidden_size), (hidden_size, action_size)).astype(np.float32)
        self.b2 = np.zeros(action_size, dtype=np.float32)

    def predict(self, state: np.ndarray) -> np.ndarray:
        x = np.asarray(state, dtype=np.float32).reshape(1, -1)
        hidden = np.maximum(0.0, x @ self.w1 + self.b1)
        return (hidden @ self.w2 + self.b2)[0]

    def choose_action(self, state: np.ndarray, explore: bool = True) -> int:
        if explore and random.random() < self.epsilon:
            return random.randrange(self.action_size)
        return int(np.argmax(self.predict(state)))

    def learn(self, batch: list[Transition]) -> float:
        if not batch:
            return 0.0
        losses: list[float] = []
        for item in batch:
            x = item.state.astype(np.float32).reshape(1, -1)
            h_pre = x @ self.w1 + self.b1
            h = np.maximum(0.0, h_pre)
            q = (h @ self.w2 + self.b2)[0]
            target = float(item.reward)
            if not item.done:
                target += self.gamma * float(np.max(self.predict(item.next_state)))
            error = float(np.clip(q[item.action] - target, -5.0, 5.0))
            losses.append(error * error)
            grad_out = np.zeros(self.action_size, dtype=np.float32)
            grad_out[item.action] = 2.0 * error
            grad_w2 = h.T @ grad_out.reshape(1, -1)
            grad_b2 = grad_out
            grad_h = (self.w2 @ grad_out) * (h_pre[0] > 0)
            grad_w1 = x.T @ grad_h.reshape(1, -1)
            grad_b1 = grad_h
            for grad in (grad_w1, grad_b1, grad_w2, grad_b2):
                np.clip(grad, -2.0, 2.0, out=grad)
            self.w2 -= self.learning_rate * grad_w2
            self.b2 -= self.learning_rate * grad_b2
            self.w1 -= self.learning_rate * grad_w1
            self.b1 -= self.learning_rate * grad_b1
        self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)
        return float(np.mean(losses))

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(path.suffix + ".tmp")
        with temporary.open("wb") as handle:
            np.savez_compressed(handle, w1=self.w1, b1=self.b1, w2=self.w2, b2=self.b2,
                                epsilon=np.array([self.epsilon], dtype=np.float32))
            handle.flush()
        temporary.replace(path)

    def load(self, path: Path) -> bool:
        if not path.exists():
            return False
        try:
            with np.load(path) as data:
                expected = (self.w1.shape, self.b1.shape, self.w2.shape, self.b2.shape)
                actual = (data["w1"].shape, data["b1"].shape, data["w2"].shape, data["b2"].shape)
                if expected != actual:
                    return False
                self.w1, self.b1 = data["w1"].astype(np.float32), data["b1"].astype(np.float32)
                self.w2, self.b2 = data["w2"].astype(np.float32), data["b2"].astype(np.float32)
                self.epsilon = float(data["epsilon"][0])
            return True
        except (OSError, ValueError, KeyError):
            return False
