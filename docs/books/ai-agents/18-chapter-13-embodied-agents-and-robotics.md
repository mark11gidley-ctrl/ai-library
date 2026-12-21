# Chapter 13: Embodied agents and robotics


Embodied agents act in the physical world through a body, usually a robot. They share the agent loop of Chapter 2, but the environment is continuous, partially observable and unforgiving: actions happen in milliseconds, cannot be undone with version control, and can injure people. This chapter gives a brief orientation for software-agent builders; the companion volume on reinforcement learning treats control in depth.

## 13.1 Two layers: planning and control

Most current systems split the problem. A *high-level planner* decides what to do next in symbolic or language terms (“pick up the sponge, then wipe the table”). A *low-level controller* turns that into motor commands at high frequency. SayCan showed how to join them: a language model proposes useful next skills, and learned value functions score which skills are feasible in the current physical state ([Ahn et al., 2022](https://arxiv.org/abs/2204.01691)). Voyager, in the game Minecraft, showed a language agent building a growing library of code skills through exploration ([Wang et al., 2023](https://arxiv.org/abs/2305.16291)).

## 13.2 Vision-language-action models

The dominant research direction since 2023 is the *vision-language-action* (VLA) model: a single network, usually initialised from a vision-language model, that maps camera images and an instruction directly to robot actions.

| System | Contribution | Source |
| --- | --- | --- |
| RT-1 | Transformer policy trained on a large real-robot dataset | [Brohan et al., 2022](https://arxiv.org/abs/2212.06817) |
| RT-2 | Co-trained web-scale vision-language data with robot actions expressed as tokens, transferring web knowledge to control | [Brohan et al., 2023](https://arxiv.org/abs/2307.15818) |
| Open X-Embodiment | Pooled data from many labs and robot types to train cross-embodiment policies | [Open X-Embodiment Collaboration, 2023](https://arxiv.org/abs/2310.08864) |
| OpenVLA | Open-source 7-billion-parameter VLA | [Kim et al., 2024](https://arxiv.org/abs/2406.09246) |
| π0 | Flow-matching action generation for dexterous, high-frequency control across embodiments | [Black et al., 2024](https://arxiv.org/abs/2410.24164) |
| Gemini Robotics | VLA built on a frontier multimodal model, with an embodied-reasoning variant | [Gemini Robotics Team, 2025](https://arxiv.org/abs/2503.20020) |
| GR00T N1 | Open foundation model for humanoid robots with a dual-system design | [NVIDIA, 2025](https://arxiv.org/abs/2503.14734) |

## 13.3 What makes embodiment hard

- **Data scarcity.** There is no internet-scale corpus of robot actions. Teams collect demonstrations by teleoperation, pool data across robots, and use simulation.
- **Sim-to-real transfer.** Policies trained in simulation must survive differences in physics, lighting and sensors. Domain randomisation, which trains across many randomised simulated conditions, remains a core technique ([Tobin et al., 2017](https://arxiv.org/abs/1703.06907)).
- **Real-time constraints.** A large model cannot replan at the control frequency a robot arm needs, which is why most systems pair a slow deliberative model with a fast reactive one, an echo of the deliberative and reactive architectures of Chapter 1.
- **Safety.** Physical harm is irreversible. Embodied agents need hard limits on force, speed and workspace enforced below the learned policy, emergency stops, and conservative behaviour near people.

## 13.4 Lessons that transfer to software agents

Robotics teams learned early what software-agent teams are relearning: enforce safety constraints in a layer the learned policy cannot override; separate slow planning from fast execution; evaluate in realistic environments rather than on static datasets; and expect a long tail of rare situations that no training set covers.

## Chapter summary

- Embodied agents pair a high-level planner with a low-level controller, or fuse them in a vision-language-action model.
- VLAs transfer knowledge from web-scale data to robot control; data scarcity, sim-to-real transfer and real-time limits remain hard.
- Safety constraints belong in a layer below the learned policy, a principle that applies equally to software agents.

## Further reading

- Brohan et al., [RT-2](https://arxiv.org/abs/2307.15818).
- Black et al., [π0: A Vision-Language-Action Flow Model for General Robot Control](https://arxiv.org/abs/2410.24164).
- Open X-Embodiment Collaboration, [Open X-Embodiment](https://arxiv.org/abs/2310.08864).
