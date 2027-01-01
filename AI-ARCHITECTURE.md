# ALB-1 — Artificial Life Brain Architecture (V0.1)

## Design contract

- One agent only: `ALB-001`.
- No external model provider, LLM, AI API, or API key.
- The learner starts with randomly initialized neural weights, not pretrained human knowledge.
- The agent learns a narrow action policy from numeric observations and reward feedback.
- Model weights, world snapshot, episodic log, and replay transitions are persisted locally.

## Perception vector

There are two environment objects. Each contributes nine numeric features: normalized relative X, normalized relative Z, normalized distance, radius, red, green, blue, shape code, and touched flag. Eight internal/body/affect features follow: energy, curiosity, hunger, normalized agent X, normalized agent Z, mood valence, arousal, and frustration. Total: 26 values.

Object IDs and object names are not included in the neural input.

## Action space

| Index | Action |
|---:|---|
| 0 | wait |
| 1 | move forward |
| 2 | move backward |
| 3 | move left |
| 4 | move right |
| 5 | touch nearest object |
| 6 | rest |

## Learning loop

1. Observe the numeric state.
2. Choose an action using epsilon-greedy exploration.
3. Apply the action in the home environment.
4. Receive a reward and next observation.
5. Persist the transition in SQLite.
6. Train the two-layer neural Q-network on sampled replay transitions.
7. Save neural weights and world snapshot periodically.

## Memory tiers

- Working memory: latest 24 events in RAM; naturally disappears on process restart.
- Episodic memory: action/outcome records in SQLite.
- Replay memory: state/action/reward/next-state transitions in SQLite, reloaded at startup (up to 5,000 entries).
- Learned parameters: NumPy checkpoint file (`alb1_brain.npz`).
- Computational affect: mood valence, arousal, and frustration are updated from action outcomes and body state; these values influence future observations but are not evidence of consciousness or subjective feeling.
- World state: SQLite metadata snapshot.

This is a practical hybrid persistence design. It is not a human-like autobiographical memory system.

## Player teaching

The player may add a bounded scalar reward to the latest action. Positive feedback reinforces the state-action pair; negative feedback discourages it. The current version cannot interpret spoken or written lessons.

## V0.1 exclusions

No language learning, raw-pixel visual learning, audio perception, realistic developmental biology, multi-agent society, or evidence of real emotions. The browser character is a procedural placeholder mesh.
