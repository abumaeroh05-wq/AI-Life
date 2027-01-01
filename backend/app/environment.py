"""Small sensory world. The agent receives numbers, not object names or labels."""
from __future__ import annotations
from dataclasses import dataclass, asdict
import math
import random
import numpy as np


@dataclass
class WorldObject:
    object_id: str
    x: float
    z: float
    radius: float
    color: tuple[float, float, float]
    shape_code: float
    touched: bool = False

    def public(self) -> dict:
        data = asdict(self)
        data["color"] = list(self.color)
        return data


class HomeEnvironment:
    def __init__(self) -> None:
        self.agent_x, self.agent_z = -1.6, 0.4
        self.energy, self.curiosity, self.hunger = 0.85, 0.65, 0.15
        self.mood_valence, self.arousal, self.frustration = 0.0, 0.25, 0.0
        self.ticks = 0
        self.objects = [
            WorldObject("object_01", 1.25, -0.3, 0.34, (0.92, 0.18, 0.14), 0.2),
            WorldObject("object_02", -0.2, -1.8, 0.42, (0.18, 0.42, 0.94), 0.8),
        ]
        self.last_distance = self._nearest_distance()
        self.last_action = "waiting"

    def _nearest_distance(self) -> float:
        return min(math.hypot(o.x-self.agent_x, o.z-self.agent_z) for o in self.objects)

    def observe(self) -> np.ndarray:
        features = []
        for obj in self.objects:
            dx, dz = (obj.x-self.agent_x)/5.0, (obj.z-self.agent_z)/5.0
            features.extend([dx, dz, min(1.0, math.hypot(dx, dz)), obj.radius,
                             *obj.color, obj.shape_code, float(obj.touched)])
        features.extend([self.energy, self.curiosity, self.hunger, self.agent_x/5.0,
                         self.agent_z/5.0, self.mood_valence, self.arousal, self.frustration])
        return np.asarray(features, dtype=np.float32)

    def step(self, action: int) -> tuple[float, bool, dict]:
        names = ["wait", "move_forward", "move_backward", "move_left", "move_right", "touch", "rest"]
        self.ticks += 1
        reward, newly_discovered = -0.012, False
        if action == 1: self.agent_z -= 0.22
        elif action == 2: self.agent_z += 0.22
        elif action == 3: self.agent_x -= 0.22
        elif action == 4: self.agent_x += 0.22
        elif action == 5:
            nearest = min(self.objects, key=lambda o: math.hypot(o.x-self.agent_x, o.z-self.agent_z))
            distance = math.hypot(nearest.x-self.agent_x, nearest.z-self.agent_z)
            if distance <= nearest.radius + 0.36:
                if not nearest.touched:
                    nearest.touched, newly_discovered = True, True
                    reward += 3.0
                    self.curiosity = min(1.0, self.curiosity + 0.08)
                else: reward += 0.15
            else: reward -= 0.08
        elif action == 6:
            self.energy = min(1.0, self.energy + 0.16)
            reward += 0.12 if self.energy < 0.95 else -0.01
        else: reward -= 0.05
        self.agent_x = float(np.clip(self.agent_x, -4.0, 4.0))
        self.agent_z = float(np.clip(self.agent_z, -4.0, 4.0))
        new_distance = self._nearest_distance()
        if action in (1, 2, 3, 4):
            reward += float(np.clip((self.last_distance-new_distance)*0.16, -0.08, 0.08))
            self.energy = max(0.0, self.energy-0.003)
        self.last_distance = new_distance
        self.hunger = min(1.0, self.hunger+0.0008)
        self.energy = max(0.0, self.energy-0.0003)
        self.curiosity = float(np.clip(self.curiosity+random.uniform(-0.003, 0.003), 0.0, 1.0))
        self.mood_valence = float(np.clip(self.mood_valence*0.965+np.tanh(reward)*0.035, -1.0, 1.0))
        self.arousal = float(np.clip(self.arousal*0.94+min(1.0, abs(reward))*0.06, 0.0, 1.0))
        self.frustration = float(np.clip(self.frustration*0.985+max(0.0, -reward)*0.035, 0.0, 1.0))
        if action == 6:
            self.arousal = max(0.0, self.arousal-0.08)
            self.frustration = max(0.0, self.frustration-0.025)
        self.last_action = names[action]
        return reward, False, {"action": self.last_action, "new_discovery": newly_discovered,
                               "affect": self.affect_public()}

    def affect_public(self) -> dict:
        return {"mood_valence": self.mood_valence, "arousal": self.arousal, "frustration": self.frustration}

    def public(self) -> dict:
        return {"agent": {"x": self.agent_x, "z": self.agent_z, "energy": self.energy,
                          "curiosity": self.curiosity, "hunger": self.hunger},
                "affect": self.affect_public(), "objects": [o.public() for o in self.objects],
                "ticks": self.ticks, "last_action": self.last_action}

    def snapshot(self) -> dict:
        return {"agent_x": self.agent_x, "agent_z": self.agent_z, "energy": self.energy,
                "curiosity": self.curiosity, "hunger": self.hunger, "mood_valence": self.mood_valence,
                "arousal": self.arousal, "frustration": self.frustration, "ticks": self.ticks,
                "last_distance": self.last_distance, "last_action": self.last_action,
                "objects": [o.public() for o in self.objects]}

    def restore(self, data: dict) -> None:
        try:
            self.agent_x, self.agent_z = float(data["agent_x"]), float(data["agent_z"])
            self.energy, self.curiosity, self.hunger = float(data["energy"]), float(data["curiosity"]), float(data["hunger"])
            self.mood_valence = float(data.get("mood_valence", 0.0))
            self.arousal, self.frustration = float(data.get("arousal", 0.25)), float(data.get("frustration", 0.0))
            self.ticks, self.last_action = int(data["ticks"]), str(data.get("last_action", "waiting"))
            self.objects = [WorldObject(str(o["object_id"]), float(o["x"]), float(o["z"]), float(o["radius"]),
                           tuple(float(c) for c in o["color"]), float(o["shape_code"]), bool(o.get("touched", False)))
                           for o in data["objects"]]
            self.last_distance = self._nearest_distance()
        except (KeyError, TypeError, ValueError, IndexError):
            self.__init__()
