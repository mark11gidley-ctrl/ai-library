# Chapter 6. Interconnects and data-center scale


Frontier models are trained and served on tens of thousands of chips, so the network between chips, the electricity feeding them and the cooling around them are now first-order design limits. The unit of compute has moved from the chip to the rack: a 72-GPU rack wired as one scale-up domain.

## 6.1 Scale-up and scale-out

Two networks coexist in an AI cluster:

- Scale-up links a small group of accelerators with very high bandwidth and low latency, so they can act almost as one large chip. Examples: NVIDIA NVLink and NVSwitch, Google’s TPU ICI, AWS NeuronLink, and the open Ultra Accelerator Link (UALink) used in AMD’s Helios.
- Scale-out links many such groups across the data center, at lower bandwidth per chip. Examples: InfiniBand and Ethernet with RDMA (RoCE). The Ultra Ethernet Consortium published its first specification in 2025 to make Ethernet competitive for AI.

| System | Scale-up domain | Scale-up bandwidth | Source |
| --- | --- | --- | --- |
| NVIDIA GB300 NVL72 | 72 GPUs | 130 TB/s total | NVIDIA product page |
| NVIDIA Vera Rubin NVL72 | 72 GPUs | 260 TB/s (CES press release) or 216 TB/s (product page) | NVIDIA, Jan and Dec 2026 |
| AMD Helios | 72 MI400-series GPUs | 260 TB/s | AMD, 2025 |
| AWS Trn3 UltraServer | 144 chips | 2 TB/s per chip | AWS Trn3 page |
| Google TPU7x pod | 9,216 chips | 1.2 TB/s per chip, 3D torus | Google Cloud docs |

The two NVIDIA Rubin bandwidth figures disagree (3.6 TB/s per GPU in the January 2026 press release, 3 TB/s per GPU on the December 2026 product page); treat the product page as current and check the final datasheet.

## 6.2 Collective communication

Distributed training depends on collectives: all-reduce (sum gradients across workers), all-gather, reduce-scatter and all-to-all. For a ring all-reduce of S bytes over p workers, each worker sends and receives about:

$$
V = \frac{2(p-1)}{p}\,S \qquad T_{\text{all-reduce}} \approx \frac{2(p-1)}{p}\cdot\frac{S}{B_{\text{link}}} + 2(p-1)\,\alpha
$$


where B\_link is per-worker bandwidth and α is per-step latency. The bandwidth term is almost independent of p, which is why ring and tree algorithms (implemented in libraries such as NCCL) scale well.

## 6.3 Worked calculation: why tensor parallelism stays inside the rack

The BF16 gradients of a 70-billion-parameter model are 140 GB. All-reducing them once per step:

- Over a 400 Gb/s scale-out link (50 GB/s): about 2 × 140 / 50 = 5.6 seconds.
- Over a scale-up link of about 1.8 TB/s per GPU: about 2 × 140 / 1,800 ≈ 0.16 seconds.

The 35× gap is why the most communication-heavy parallelism runs inside the scale-up domain, and why data-parallel gradient traffic is sharded, compressed and overlapped with computation.

## 6.4 Parallelism strategies

1. Data parallelism: each worker holds a full model copy and processes different data; gradients are all-reduced. ZeRO and FSDP shard optimizer state, gradients and weights across workers to save memory (Rajbhandari et al., 2020).
2. Tensor parallelism: individual matrix multiplies are split across chips, with an all-reduce inside every layer (Shoeybi et al., 2019). Needs scale-up bandwidth.
3. Pipeline parallelism: layers are split into stages on different chips, and micro-batches flow through them (Huang et al., 2019). With p stages and m micro-batches, the idle bubble fraction is about (p − 1)/(m + p − 1).
4. Expert parallelism: in mixture-of-experts models, experts live on different chips and tokens are routed with all-to-all communication (Lepikhin et al., 2021; Fedus, Zoph and Shazeer, 2022).
5. Sequence or context parallelism: very long sequences are split across chips, for example with ring attention (Liu, Zaharia and Abbeel, 2023).

Large runs combine all of these (Narayanan et al., 2021). The rule of thumb: put the most bandwidth-hungry dimension (tensor, then expert) on the fastest links.

## 6.5 Power

Power is now the scarcest input. Flagship accelerators draw well over 1 kW each, and dense 72-GPU racks draw on the order of 100 kW or more (approximate industry figure for Blackwell-generation racks), against perhaps 10 to 20 kW for a traditional server rack. Operators are building campuses measured in hundreds of megawatts to gigawatts, and grid connection has become a gating item for new capacity (IEA, 2025). NVIDIA has announced a move to 800-volt DC power distribution inside future AI facilities to cut conversion losses and copper.

## 6.6 Cooling

Air cooling cannot remove 100 kW from a rack. Blackwell- and Rubin-class racks use direct-to-chip liquid cooling: cold plates on each processor with coolant loops to facility heat exchangers. Immersion cooling is used in some deployments. Facility efficiency is measured by power usage effectiveness:

$$
\text{PUE} = \frac{\text{total facility energy}}{\text{IT equipment energy}}
$$


A PUE of 1.1, typical of the best hyperscale sites, means 10% overhead for cooling and power conversion. Liquid cooling can also save water when it allows dry coolers instead of evaporative towers, a trade-off discussed in Chapter 12.

## 6.7 Reliability at scale

With tens of thousands of components, something fails every few hours. Meta reported 466 job interruptions during a 54-day period of Llama 3 pretraining on 16,384 H100 GPUs, most caused by hardware, with GPUs and HBM the largest single category (Dubey et al., 2024). Large-scale training therefore depends on fast checkpointing, automatic detection of slow or faulty nodes, and spare capacity.

## Summary

- Scale-up domains (NVLink, ICI, UALink) carry tensor and expert parallelism; scale-out networks carry data parallelism.
- All-reduce cost is about 2S/B per step, nearly independent of worker count.
- Racks of 100 kW and more require liquid cooling; power availability gates new clusters.
- Failures are routine at scale and must be engineered for.

## Reading list

- Shoeybi et al. (2019). Megatron-LM: Training Multi-Billion Parameter Language Models Using Model Parallelism. arXiv:1909.08053.
- Narayanan et al. (2021). Efficient Large-Scale Language Model Training on GPU Clusters Using Megatron-LM. SC21.
- Huang et al. (2019). GPipe: Efficient Training of Giant Neural Networks using Pipeline Parallelism. NeurIPS 2019.
- Lepikhin et al. (2021). GShard: Scaling Giant Models with Conditional Computation and Automatic Sharding. ICLR 2021.
- Fedus, Zoph and Shazeer (2022). Switch Transformers. JMLR 23.
- Liu, Zaharia and Abbeel (2023). Ring Attention with Blockwise Transformers for Near-Infinite Context. arXiv:2310.01889.
- Dubey et al. (2024). The Llama 3 Herd of Models. arXiv:2407.21783.
- Barroso, Hölzle and Ranganathan. The Datacenter as a Computer, 3rd edition (2018).
