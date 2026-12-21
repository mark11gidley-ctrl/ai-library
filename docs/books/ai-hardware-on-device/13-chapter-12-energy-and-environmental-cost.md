# Chapter 12. Energy and environmental cost


Data centres used about 415 TWh of electricity in 2024, roughly 1.5% of global consumption, and the International Energy Agency projects about 945 TWh by 2030, driven mainly by AI (IEA, 2025). Per-query energy has fallen fast, but total demand is rising faster, so measuring and reducing energy is now part of the AI engineer’s job.

## 12.1 The big picture

Key figures from the IEA’s Energy and AI report (April 2025, read December 2026):

- 2024 data-centre electricity: about 415 TWh, around 1.5% of world electricity, growing about 12% per year since 2017.
- 2030 projection: about 945 TWh in the base case; data centres account for nearly half of US electricity-demand growth to 2030.
- Regional shares in 2024: United States 45%, China 25%, Europe 15%.
- Emissions: about 180 Mt CO2 today, rising to about 300 Mt by 2035 in the base case.

These are projections with wide uncertainty; the IEA’s 2035 range runs from 700 to 1,700 TWh across scenarios.

## 12.2 The accounting equations

$$
E_{\text{facility}} = E_{\text{IT}} \times \text{PUE} \qquad \text{CO}_2\text{e} = E_{\text{facility}} \times CI_{\text{grid}} + \text{embodied}
$$


CI\_grid is the carbon intensity of the electricity (kg CO2e per kWh), which varies by more than a factor of ten between grids and by hour of day. Embodied emissions come from manufacturing chips, servers and buildings; for efficient, low-carbon-powered data centres they can be a large share of the total (Gupta et al., 2021). Water use has two parts: water evaporated for cooling at the site, and water consumed generating the electricity (Li et al., 2023).

## 12.3 Worked calculation: a training run

Take the run from Chapter 1: about 1.75 million GPU-hours. Assume 1.2 kW per GPU including its share of host, network and storage (an assumption), PUE 1.1, and two grid scenarios.

1. IT energy: 1.75 × 10^6 h × 1.2 kW = 2.1 GWh.
2. Facility energy: 2.1 × 1.1 ≈ 2.3 GWh.
3. Emissions at 0.4 kg CO2e/kWh (a fossil-heavy grid): about 920 t CO2e.
4. Emissions at 0.05 kg CO2e/kWh (a low-carbon grid): about 115 t CO2e.

Location and timing change operational emissions by eight times here, more than most algorithmic tweaks. For historical calibration, Patterson et al. (2021) estimated GPT-3’s training at about 1,287 MWh and 552 t CO2e, and Luccioni et al. (2023) estimated BLOOM’s at about 433 MWh with much lower emissions on France’s low-carbon grid.

## 12.4 Inference now dominates

Training is a one-time cost; inference repeats for every user, every day. Google reported that the median Gemini Apps text prompt in May 2025 used 0.24 Wh, emitted 0.03 g CO2e and consumed 0.26 mL of water, counting idle capacity, host CPUs and data-centre overhead; counting only active accelerators gave 0.10 Wh (Google, August 2025; not independently verified). Google also reported a 33× reduction in energy per median prompt over the preceding 12 months.

Scale it up: one billion such prompts a day is 0.24 Wh × 10^9 = 240 MWh per day, about 88 GWh per year. Long reasoning traces, image and video generation and long contexts cost far more per request than a median text prompt; generative tasks use substantially more energy than classification tasks of similar purpose (Luccioni, Jernite and Strubell, 2024).

## 12.5 How to measure

- Read accelerator power through vendor interfaces (for example NVML on NVIDIA GPUs) and integrate over time; add host, network and PUE overheads.
- Use tools such as CodeCarbon or Zeus (You, Chung and Chowdhury, 2023) for automated tracking and energy-aware tuning.
- Report energy per unit of useful output (per training run, per 1,000 queries, per million tokens), with hardware, location and boundary stated, as Google’s methodology note does.
- On devices, measure energy per inference and sustained thermal behaviour (Chapters 10 and 11).

## 12.6 How to reduce

| Lever | Typical effect | Chapter |
| --- | --- | --- |
| Use a smaller or distilled model where quality allows | Proportional to parameters per token | 9 |
| Quantize to FP8 or 4-bit | Fewer bytes and cheaper arithmetic per token | 3, 8 |
| Batch and cache (KV, prefix) | Amortizes weight reads across requests | 8 |
| Speculative decoding | More tokens per weight read | 8 |
| Raise utilization (MFU) | Less idle power per useful FLOP | 6, 7 |
| Run where and when the grid is cleaner | Large changes in CO2e for the same energy | 12 |
| Choose efficient cooling and siting | Lower PUE and water use | 6 |
| Extend hardware life | Spreads embodied emissions | 12 |

Beware the rebound effect: cheaper inference tends to increase total use. Efficiency is necessary but not sufficient for lower total impact.

## Summary

- Data centres used about 415 TWh in 2024; the IEA projects about 945 TWh by 2030.
- Emissions = energy × PUE × grid carbon intensity, plus embodied manufacturing emissions.
- Inference now dominates lifetime energy for widely used models.
- Measure energy per useful output with a stated boundary; the same levers that cut cost cut energy.

## Reading list

- International Energy Agency (2025). Energy and AI. iea.org/reports/energy-and-ai
- Strubell, Ganesh and McCallum (2019). Energy and Policy Considerations for Deep Learning in NLP. ACL 2019.
- Patterson et al. (2021). Carbon Emissions and Large Neural Network Training. arXiv:2104.10350.
- Luccioni, Viguier and Ligozat (2023). Estimating the Carbon Footprint of BLOOM, a 176B Parameter Language Model. JMLR 24.
- Luccioni, Jernite and Strubell (2024). Power Hungry Processing: Watts Driving the Cost of AI Deployment? FAccT 2024.
- Li et al. (2023). Making AI Less “Thirsty”: Uncovering and Addressing the Secret Water Footprint of AI Models. arXiv:2304.03271.
- Gupta et al. (2021). Chasing Carbon: The Elusive Environmental Footprint of Computing. HPCA 2021.
- You, Chung and Chowdhury (2023). Zeus: Understanding and Optimizing GPU Energy Consumption of DNN Training. NSDI 2023.
- Google Cloud (2025). Measuring the environmental impact of AI inference. Google Cloud blog; technical paper arXiv:2508.15734.
