# Chapter 10. RL in robotics and sim-to-real transfer


Legged locomotion is where deep RL has had its clearest real-world success: most agile quadruped and humanoid controllers shown in recent years were trained with RL in simulation and transferred to hardware. Manipulation is harder, and there RL increasingly works as a fine-tuning stage on top of large imitation-trained policies.

## 10.1 What makes robots hard for RL

- **Data is slow and costly.** A real robot collects perhaps hours of experience per day, wears out, and needs manual resets.
- **Safety.** Random exploration can break hardware or hurt people.
- **Partial observability and latency.** Sensors are noisy, contacts are hard to perceive, and control loops have delays of tens of milliseconds.
- **Reward specification.** “Fold the shirt neatly” has no obvious scalar reward; dense hand-designed rewards are easy to hack (Chapter 12).

Simulation solves the first two problems and creates a new one: the **reality gap** between simulated and real physics, sensing and actuation.

## 10.2 Massively parallel simulation

GPU-based simulators run thousands of robot instances in parallel on one GPU: Isaac Gym (Makoviychuk et al., 2021) and its successor Isaac Lab, Brax (Freeman et al., 2021), and MuJoCo’s JAX backend MJX with the MuJoCo Playground task suite (Zakka et al., 2025). Rudin, Hoeller, Reist and Hutter (2022) trained a quadruped to walk on rough terrain in under 20 minutes of wall-clock time with PPO and 4,096 parallel environments. Cheap, parallel data is why on-policy PPO, rather than more sample-efficient off-policy methods, dominates sim-based robot learning.

## 10.3 Crossing the reality gap

**Domain randomisation** trains across many simulated variations of masses, friction, motor strength, latency, sensor noise and visuals, so the real world looks like just another sample (Tobin et al., 2017; Peng, Andrychowicz, Zaremba and Abbeel, 2018). OpenAI’s dexterous hand solved a Rubik’s cube with automatic domain randomisation, which widens the randomisation ranges as the policy masters them (OpenAI et al., 2019).

The snippet below shows the idea in miniature. A linear controller for a point mass is tuned either in one nominal simulator (mass 1, no delay) or across 20 randomised simulators (mass 0.5 to 2, delay 0 to 3 steps), then tested on a “real” system with mass 2 and a 3-step delay.

```python
import numpy as np
from itertools import product

def cost(k1, k2, mass, delay, dt=0.05, steps=200):
    x, v, buf, c = 1.0, 0.0, [0.0] * (delay + 1), 0.0
    for _ in range(steps):
        buf.append(-k1 * x - k2 * v)
        u = np.clip(buf.pop(0), -5, 5)            # actuator delay and saturation
        v += dt * u / mass
        x += dt * v
        c += x * x + 0.001 * u * u
        if abs(x) > 10:
            return 1e6                            # diverged
    return c

gains = list(product(np.linspace(1, 40, 40), np.linspace(0.5, 20, 40)))
rng = np.random.default_rng(0)
sims = [(rng.uniform(0.5, 2.0), int(rng.integers(0, 4))) for _ in range(20)]

nominal = min(gains, key=lambda g: cost(*g, mass=1.0, delay=0))
randomised = min(gains, key=lambda g: np.mean([cost(*g, m, d) for m, d in sims]))

real = dict(mass=2.0, delay=3)
for name, g in [("nominal sim", nominal), ("randomised sims", randomised)]:
    print(f"{name:16s} gains=({g[0]:4.1f},{g[1]:4.1f})  sim cost={cost(*g, 1.0, 0):7.1f}  real cost={cost(*g, **real):9.1f}")
```

Output:

```
nominal sim      gains=(17.0, 5.5)  sim cost=    7.3  real cost=     31.4
randomised sims  gains=( 8.0, 5.0)  sim cost=    8.2  real cost=     13.5
```

The nominal controller is slightly better in its own simulator but more than twice as costly on the real system, because its aggressive gains oscillate once delay is added. Randomisation buys robustness at a small price in nominal performance, exactly the trade seen at full scale.

Other tools complement randomisation:

- **System identification and actuator models.** Hwangbo et al. (2019) learned a neural network model of ANYmal’s series-elastic actuators from real data and inserted it into the simulator, which closed much of the gap.
- **Privileged teacher, student distillation.** Train a teacher policy that sees simulator-only information (terrain heights, friction, contact states), then distil it into a student that sees only real sensors and uses its history to infer what it cannot see. Lee et al. (2020) used this for ANYmal’s blind locomotion over challenging terrain; Miki et al. (2022) added perception for hiking trails.
- **Online adaptation.** Rapid Motor Adaptation (Kumar, Fu, Pathak and Malik, 2021) learns to estimate a latent “extrinsics” vector from recent states and actions, adapting within fractions of a second to new payloads and terrain.

## 10.4 Design choices that matter

| Choice | Common practice | Reason |
| --- | --- | --- |
| Action space | Joint position targets tracked by a PD controller at high frequency | Smoother, safer and easier to learn than raw torques |
| Policy rate | 50 Hz policy over a 500 Hz to 1 kHz low-level controller | Matches what the network and actuators can handle |
| Observations | Proprioception plus a short history; optional height map or camera | History lets the policy infer hidden dynamics |
| Reward | Task term (velocity tracking) plus regularisers (energy, joint limits, smoothness, foot clearance) | Unregularised policies exploit the simulator and vibrate |
| Curriculum | Terrain difficulty increases as the policy succeeds | Keeps the task learnable throughout |
| Motion priors | Reference motions via imitation (DeepMimic; Peng et al., 2018) or adversarial motion priors (AMP; Peng et al., 2021) | Produces natural gaits without hand-tuned style terms |

## 10.5 Landmark results

- **Agile quadrupeds.** ANYmal and other quadrupeds trained in simulation now traverse stairs, rubble and snow, and perform parkour.
- **Drone racing.** Swift (Kaufmann et al., *Nature*, 2023) beat human world-champion drone pilots in head-to-head races, using a policy trained with model-free RL in simulation and a residual model of perception and dynamics errors fitted from real data.
- **Humanoids.** Radosavovic et al. (*Science Robotics*, 2024) deployed a transformer locomotion policy trained purely in simulation on a full-size humanoid outdoors; Haarnoja et al. (*Science Robotics*, 2024) trained small bipedal robots to play one-on-one soccer with deep RL, and the learned behaviours included fast recovery from falls.
- **Real-world RL for manipulation.** SERL and HIL-SERL (Luo et al., 2024; 2025) learned precise assembly and manipulation tasks directly on real robots in one to a few hours by combining sample-efficient off-policy RL (RLPD), learned reward classifiers and occasional human corrections.

## 10.6 RL on top of robot foundation models

Vision-language-action (VLA) models such as RT-2 (Brohan et al., 2023) and π₀ (Black et al., 2024) are trained mainly by imitation on large demonstration datasets. Imitation alone caps performance at the demonstrator’s level and compounds small errors. The current trend is to add an RL stage. Physical Intelligence’s π\*₀.₆ (November 2025) fine-tuned its π₀.₆ VLA with a method it calls Recap, combining offline RL pre-training, demonstrations, and on-robot experience with expert corrections. A learned value function labels each action with its advantage, and the policy is trained conditioned on that advantage, then asked for high-advantage actions at run time. The company reported more than doubled throughput and roughly halved failure rates on its hardest tasks, including making espresso drinks and folding laundry. These figures are the company’s own and were not independently replicated at the time of writing.

## 10.7 Safety in practice

Use torque and velocity limits enforced below the policy, a supervisory controller that can override it, staged deployment from simulation to tethered tests to free operation, and conservative policies (Chapter 8) when learning from logged real data. Constrained MDPs (Chapter 2) provide the formal framework when safety costs can be measured.

## Summary

- Massively parallel GPU simulation makes PPO the default for training locomotion policies in minutes to hours.
- Domain randomisation, actuator modelling, teacher–student distillation and online adaptation close the reality gap.
- For manipulation, RL is increasingly a fine-tuning stage on imitation-pretrained foundation models.

## Exercises

1. Extend the snippet with sensor noise in the randomised simulators. How do the chosen gains change?
2. Train a quadruped in MuJoCo Playground or Isaac Lab with and without a joint-velocity penalty. Describe the gaits.
3. Write a teacher–student pipeline for a partially observed pendulum where the teacher sees the pendulum’s mass and the student sees only a history of angles.

## Reading list

- Tobin et al., “Domain Randomization for Transferring Deep Neural Networks from Simulation to the Real World,” IROS 2017.
- Hwangbo et al., “Learning Agile and Dynamic Motor Skills for Legged Robots,” *Science Robotics*, 2019.
- Lee, Hwangbo, Wellhausen, Koltun and Hutter, “Learning Quadrupedal Locomotion over Challenging Terrain,” *Science Robotics*, 2020.
- Kaufmann et al., “Champion-level Drone Racing using Deep Reinforcement Learning,” *Nature*, 2023.
- Zhao, Queralta and Westerlund, “Sim-to-Real Transfer in Deep Reinforcement Learning for Robotics: a Survey,” IEEE SSCI 2020.
- Physical Intelligence, "π\*₀.₆: a VLA That Learns From Experience," arXiv 2511.14759, 2025.
