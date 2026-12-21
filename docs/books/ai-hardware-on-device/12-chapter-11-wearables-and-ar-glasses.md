# Chapter 11. Wearables and AR glasses


Smart glasses are the hardest AI device to build: a battery of around a watt-hour, a frame that must stay comfortable against the skin, and users who expect an assistant that sees, hears and answers instantly. The winning architecture splits the work: glasses do always-on sensing and display, the phone runs mid-size models, and the cloud handles the hardest requests.

## 11.1 The constraints

- Weight: ordinary glasses weigh roughly 20 to 40 g. Meta’s Ray-Ban Display, with an in-lens colour display, weighs 69 g (Meta, September 2025). Every gram of battery competes with comfort.
- Energy: the battery must fit in thin temple arms. Capacities on the order of 0.5 to 1.5 Wh are typical of current designs (an estimate for planning, not a sourced specification for any product).
- Heat: the device touches the face and head for hours. Safety standards for equipment in prolonged skin contact limit surface temperatures to the low 40s °C (IEC 62368-1 touch-temperature limits; check the current edition for your product class). In practice this caps sustained dissipation to well under a few watts, and engineers commonly plan for about 1 W or less in the frame (rule of thumb).
- Always-on expectations: wake word, voice, camera capture and notifications must respond instantly without draining the battery.
- Social and privacy expectations: visible capture indicators, minimal retention of bystander data.

## 11.2 The energy budget equation

Battery life is energy divided by average power, and average power is the duty-cycle-weighted sum of every component:

$$
t_{\text{battery}} = \frac{E_{\text{batt}}}{P_{\text{avg}}} \qquad P_{\text{avg}} = \sum_i d_i\,P_i
$$


where d\_i is the fraction of time component i is active and P\_i its active power.

## 11.3 Worked budget: a camera-and-display AI glasses design

The values below are illustrative assumptions for a mid-2020s design, chosen to show the method. Replace them with measurements from your own hardware.

| Component | Active power | Duty cycle | Average power |
| --- | --- | --- | --- |
| SoC idle, sensors, always-on sensing hub (wake word, IMU) | 20 mW | 100% | 20 mW |
| Display and its driver | 150 mW | 20% | 30 mW |
| Camera and ISP (photos, visual queries) | 500 mW | 5% | 25 mW |
| NPU bursts for on-glass models | 800 mW | 3% | 24 mW |
| Radio to phone (Bluetooth and Wi-Fi) | 200 mW | 10% | 20 mW |
| Microphones, audio processing, speakers | 100 mW | 10% | 10 mW |
| Total |  |  | 129 mW |

With a 0.8 Wh battery, t = 0.8 / 0.129 ≈ 6.2 hours. This happens to resemble the “up to 6 hours of mixed use” Meta quotes for Ray-Ban Display, which shows the method gives plausible answers, though Meta has not published its component budget. Three lessons follow directly:

1. Always-on loads dominate. Cutting the 20 mW baseline to 10 mW adds more battery life than halving the NPU’s power.
2. Display duty cycle matters more than display peak power; show information briefly and turn it off.
3. Offloading to the phone is not free: the radio is a large line item.

## 11.4 Split compute: glasses, phone, cloud

Whether to compute locally or send data elsewhere is an energy and latency trade (Kang et al., 2017). Offload a task when:

$$
E_{\text{local}} > E_{\text{tx}} + E_{\text{idle-wait}} \quad\text{and}\quad T_{\text{tx}} + T_{\text{remote}} + T_{\text{rx}} \le T_{\text{budget}}
$$


where E\_tx is roughly the bits sent times the radio’s energy per bit. Compressing or summarizing on the glasses before sending (for example, sending text from on-glass speech recognition rather than raw audio, or embeddings rather than images) shrinks E\_tx.

A practical division of labour:

| Tier | Typical power available | Runs |
| --- | --- | --- |
| Glasses | Tens of mW sustained, short bursts near 1 W | Wake word, voice activity detection, IMU and gaze processing, image capture and compression, display composition, small models for translation captions or simple recognition |
| Phone | A few watts | Speech recognition, 1 to 4-billion-parameter language and vision models, personal context, rendering assistance |
| Cloud | Effectively unlimited | Frontier multimodal models, search, long-context reasoning, heavy generation |

Qualcomm’s Snapdragon AR1+ Gen 1 (announced June 2025) moves the boundary toward the glasses: it is about 26% smaller than its predecessor, uses a third-generation Hexagon NPU, runs small language models entirely on the glasses for assistant and translation features without a phone, has dual ISPs (12 MP photos, 6 MP video), and supports single or binocular displays up to 1280 × 1280 per eye at 60 fps (Qualcomm product page, read December 2026).

## 11.5 Latency targets

- Head-locked information (captions, notifications): a few hundred milliseconds is acceptable.
- World-locked AR content: the virtual image must track head motion. Motion-to-photon latency of around 20 ms or less is the commonly cited target to avoid visible swim and discomfort (industry rule of thumb), which is why pose tracking and late-stage reprojection must run on the glasses, never over a radio link.
- Conversational answers: about one second to the first word feels natural; speculative decoding (Chapter 8) and streaming text-to-speech help.

## 11.6 Design techniques

1. Cascades: a microwatt-to-milliwatt detector (motion, voice activity, wake word) gates a larger model, which gates the phone or cloud. Most of the time only the first stage runs.
2. Race to sleep: finish bursts quickly at high efficiency, then power-gate everything. Measure energy per task, not power.
3. Event-driven sensing: capture images only on request or on a strong trigger; this also respects bystanders.
4. Low-bit models: INT4 and INT2 weights shrink both memory and energy (Chapters 3 and 8); NPUs such as the Snapdragon 8 Elite Gen 5 now support INT2.
5. Thermal layout: place the SoC and battery to spread heat along the frame, away from the hottest skin-contact points; use the frame as a heat spreader.
6. Display efficiency: small, bright, short-duration content; monocular displays save power and cost, binocular ones improve comfort and depth.
7. Input efficiency: Meta pairs Ray-Ban Display with an EMG wristband (Neural Band, up to 18 hours of battery) that processes raw signals on the band and sends compact gesture events, keeping that work off the glasses.

## 11.7 Products and platforms to study

| Product or platform | What it shows | Source |
| --- | --- | --- |
| Meta Ray-Ban Display (Sept 2025, $799 with Neural Band) | Monocular in-lens display at 42 pixels per degree, 69 g, up to 6 h mixed use, 30 h with case | Meta, September 2025 |
| Snapdragon AR1+ Gen 1 (2025) | On-glass small language models; binocular display support | Qualcomm |
| Snapdragon AR1 Gen 1 (2023) | Camera-first AI glasses chip used in earlier Ray-Ban Meta glasses | Qualcomm |
| Project Aria (Meta research) | Egocentric sensing research glasses and datasets | Engel et al., 2023 |
| Ego4D | Large first-person video dataset for training glasses perception | Grauman et al., 2022 |

## 11.8 A design checklist for AI glasses

1. Write the target battery life and weight first; derive the average power budget.
2. List every always-on load and drive it down before optimizing peak loads.
3. Decide the split across glasses, phone and cloud for each feature, with latency and energy for each path.
4. Choose the on-glass model sizes from memory and energy per inference, not TOPS.
5. Validate surface temperatures over long sessions in warm ambient conditions.
6. Design privacy in: capture indicators, on-device processing where possible, short retention.
7. Test in sunlight, in noise, and on poor connections, because the cloud is not always there.

## Summary

- Glasses live on roughly a watt-hour and well under a few watts of sustained heat.
- Battery life is the duty-cycle-weighted sum of component powers; always-on loads dominate.
- Split compute across glasses, phone and cloud by energy and latency, keeping pose tracking local.
- Cascades, race-to-sleep, low-bit models and careful thermal layout make all-day AI feasible.

## Reading list

- Kang et al. (2017). Neurosurgeon: Collaborative Intelligence Between the Cloud and Mobile Edge. ASPLOS 2017.
- Engel et al. (2023). Project Aria: A New Tool for Egocentric Multi-Modal AI Research. arXiv:2308.13561.
- Grauman et al. (2022). Ego4D: Around the World in 3,000 Hours of Egocentric Video. CVPR 2022.
- Meta (2025). Meta Ray-Ban Display: AI glasses with an EMG wristband. Meta blog, 17 September 2025.
- Qualcomm. Snapdragon AR1+ Gen 1 Platform product page.
- IEC 62368-1. Audio/video, information and communication technology equipment, Part 1: Safety requirements (touch-temperature limits).
