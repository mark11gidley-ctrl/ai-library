# Chapter 14. Future directions


The next decade of AI hardware will be shaped less by faster transistors than by moving data more cheaply: light instead of copper between chips, memory and compute merged, and three-dimensional stacking. Photonic, neuromorphic and analog computing each attack the energy of data movement, but as of 2026 only optical interconnect is in mainstream deployment.

## 14.1 Where today’s scaling runs out

- Transistor density still improves, but cost per transistor at the leading edge has stopped falling quickly, and gains per node have shrunk to tens of percent (Chapter 13).
- Reticle size caps a single die, so performance growth now comes from more dies per package and more packages per rack.
- Memory bandwidth grows more slowly than compute (Chapter 1), and energy per bit moved off-chip dominates.
- Power per rack and per campus is approaching the limits of cooling and grid supply (Chapters 6 and 12).

## 14.2 Chiplets, 3D stacking and memory

The nearest-term changes are evolutionary and already under way:

- Chiplets with standard die-to-die interfaces (such as UCIe) let designers mix process nodes and reuse dies.
- 3D stacking places SRAM or logic directly on top of compute dies, shortening wires; TSMC’s SoIC is one example.
- HBM continues to widen and stack higher (HBM4 in 2026, HBM4E planned for NVIDIA’s Rubin Ultra in 2027 per Tom’s Hardware), and memory pooling over CXL extends capacity at lower bandwidth.
- Processing near or in memory puts simple arithmetic inside memory devices to avoid moving data at all.

## 14.3 Photonics

Light carries data over distance with little loss and no resistive heating, and can multiply by interference.

- Optical interconnect is the mature application. Co-packaged optics place optical engines beside switch chips to cut the power of electrical links; NVIDIA announced silicon-photonics networking switches in 2025, with the first InfiniBand versions expected in early 2026 (Tom’s Hardware, November 2025). Google’s TPU pods have used optical circuit switches to reconfigure topology since TPU v4 (Jouppi et al., 2023).
- Optical computing performs matrix-vector products with interferometer meshes or other photonic circuits (Shen et al., 2017). Lightmatter reported a photonic processor running unmodified neural networks such as ResNet and BERT with near-electronic accuracy (Ahmed et al., 2025). Challenges remain: converting between electrical and optical signals is costly, precision is limited, and nonlinear operations are hard to do optically.

## 14.4 Neuromorphic computing

Neuromorphic chips imitate the brain’s event-driven, sparse spiking computation, spending energy only when signals change. IBM’s TrueNorth (Merolla et al., 2014) and Intel’s Loihi (Davies et al., 2018) demonstrated very low power for suitable tasks, and Intel’s Hala Point system (2024) scaled Loihi 2 to about 1.15 billion neurons. Strengths are always-on sensing, event cameras and low-power control; weaknesses are a difficult programming model and limited advantage on dense workloads such as transformers. Watch neuromorphic ideas for wearable sensing hubs (Chapter 11) rather than for training large models.

## 14.5 Analog and in-memory computing

In analog in-memory computing, weights are stored as conductances in arrays of resistive memory devices (phase-change memory, RRAM, flash). Applying input voltages to the rows produces output currents on the columns that equal the matrix-vector product, by Ohm’s and Kirchhoff’s laws, in a single step with no weight movement:

$$
I_j = \sum_i G_{ij}\,V_i
$$


IBM demonstrated an analog AI chip with tens of millions of phase-change devices performing speech recognition with competitive accuracy and high energy efficiency (Ambrogio et al., 2023), and RRAM-based chips have run diverse models (Wan et al., 2022). The obstacles are device noise and drift, limited precision, the energy and area of analog-to-digital converters, and programming the weights. The most likely first market is low-power edge inference with fixed weights, such as wearables and sensors.

## 14.6 What to watch

| Direction | Maturity in late 2026 | What would change the picture |
| --- | --- | --- |
| Chiplets and 3D stacking | Mainstream | Standard die-to-die interfaces across vendors |
| HBM4E and memory pooling | Next generation (2027) | Cost per GB and supply growth |
| Co-packaged optics for networking | Early deployment | Reliability and serviceability at data-centre scale |
| Photonic compute | Research and first products | Cheap electro-optic conversion; on-chip nonlinearity |
| Analog in-memory compute | Research prototypes | Stable, precise devices; efficient converters; compiler support |
| Neuromorphic | Research systems | A killer application in always-on sensing |
| Algorithm-hardware co-design (low-bit, sparse, linear-time models) | Mainstream and growing | Hardware that exploits unstructured sparsity efficiently |

The safest prediction is the one this book has made throughout: whatever reduces bytes moved per useful result, in software or hardware, wins.

## Summary

- Data movement, not arithmetic, limits future efficiency; new paradigms target it directly.
- Chiplets, 3D stacking, HBM growth and optical interconnect are the near-term path.
- Photonic, neuromorphic and analog compute are promising but face precision, conversion and programmability hurdles.
- Edge and wearable inference is the most likely first home for analog and neuromorphic chips.

## Reading list

- Shen et al. (2017). Deep Learning with Coherent Nanophotonic Circuits. Nature Photonics 11.
- Ahmed et al. (2025). Universal Photonic Artificial Intelligence Acceleration. Nature 640.
- Merolla et al. (2014). A Million Spiking-Neuron Integrated Circuit with a Scalable Communication Network and Interface. Science 345.
- Davies et al. (2018). Loihi: A Neuromorphic Manycore Processor with On-Chip Learning. IEEE Micro 38(1).
- Ambrogio et al. (2023). An Analog-AI Chip for Energy-Efficient Speech Recognition and Transcription. Nature 620.
- Wan et al. (2022). A Compute-in-Memory Chip Based on Resistive Random-Access Memory. Nature 608.
- Sebastian et al. (2020). Memory Devices and Applications for In-Memory Computing. Nature Nanotechnology 15.
