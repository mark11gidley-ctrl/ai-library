# Chapter 13. The chip industry and supply chain as of late 2026


AI chips depend on a short chain of near-monopoly suppliers: TSMC for leading-edge manufacturing and advanced packaging, three companies for HBM, and ASML for extreme-ultraviolet lithography. As of December 2026, the binding constraints on AI compute are HBM supply, advanced packaging, electricity, and export policy, more than chip design itself.

## 13.1 How a chip gets made

| Stage | What happens | Key companies |
| --- | --- | --- |
| Architecture and design | Chip and system design | NVIDIA, AMD, Apple, Qualcomm, Intel; hyperscaler teams at Google, AWS, Microsoft, Meta, often with Broadcom or Marvell as custom-chip partners |
| Design software and IP | EDA tools and licensed cores | Synopsys, Cadence, Siemens EDA; Arm |
| Lithography and fab equipment | Machines that pattern and process wafers | ASML (sole supplier of EUV scanners), Applied Materials, Lam Research, Tokyo Electron, KLA |
| Wafer fabrication | Leading-edge logic manufacturing | TSMC (dominant), Samsung Foundry, Intel Foundry; SMIC in China |
| Memory | HBM and LPDDR | SK hynix, Samsung, Micron; CXMT developing HBM in China |
| Advanced packaging | Joining compute dies and HBM on an interposer (2.5D) or by stacking (3D) | TSMC (CoWoS, SoIC), with OSATs such as ASE and Amkor |
| Systems | Boards, racks, liquid cooling | Foxconn, Quanta, Wistron, Supermicro, Dell and others |
| Data centres | Power, cooling, buildings | Hyperscalers, neoclouds and colocation providers |

## 13.2 Leading-edge process technology

- TSMC began volume production of its N2 (2 nm-class) process in the fourth quarter of 2025, its first node with gate-all-around nanosheet transistors. TSMC claims 10 to 15% higher performance at the same power, or 25 to 30% lower power at the same performance, versus N3E, and roughly 15% higher density for mixed designs (Tom’s Hardware, December 2025). N2P and A16 (with backside power delivery) follow from late 2026.
- AMD’s MI455X uses TSMC 2 nm-class compute dies (Tom’s Hardware, July 2026); NVIDIA’s Rubin uses a 3 nm-class TSMC process (Tom’s Hardware, November 2025); AWS Trainium3 is 3 nm (AWS).
- Intel shipped Core Ultra series 3 (Panther Lake) on its 18A process in January 2026 (Intel), the first high-volume product on that node.

## 13.3 HBM: the tightest input

Every flagship accelerator needs six to twelve HBM stacks, and HBM consumes several times the wafer area of ordinary DRAM per bit. HBM4, with a 2,048-bit interface per stack, ships in 2026 parts such as NVIDIA Rubin and AMD MI455X. TrendForce reported in August 2026 that Samsung’s HBM4 yield had reached about 80% after mass production began in February, that SK hynix’s was also estimated around 80%, and that Samsung was targeting roughly 38% of the HBM market by year-end. TrendForce expects suppliers to keep pricing power through 2027 and HBM bit shipments to grow 50 to 60% in 2027 while still trailing demand. These are analyst reports, not company disclosures.

## 13.4 Advanced packaging

TSMC’s CoWoS (chip-on-wafer-on-substrate) places compute dies and HBM stacks on a silicon interposer or bridge. Capacity has been a bottleneck since the 2023 demand surge and TSMC has expanded it repeatedly. Larger packages (NVIDIA’s two-die Rubin, AMD’s 12-stack MI455X, the four-die Rubin Ultra planned for 2027) consume more interposer area each, so packaging demand grows faster than unit demand.

## 13.5 Export controls and geopolitics

US controls on advanced AI chips and chipmaking equipment, first imposed in October 2022 and tightened in 2023 and December 2024, shape where AI compute can be deployed. The Congressional Research Service summarized the state of play in December 2026 (CRS report R48642):

- January 2026: licensing for NVIDIA H200 and equivalent chips (including AMD MI325X) to China moved from a presumption of denial to case-by-case review, under conditions including third-party testing; a 25% share of proceeds was collected through a Section 232 tariff mechanism. Congress has questioned the legal authority for this.
- Approvals were reportedly granted to about ten Chinese firms by May 2026, with roughly 880,000 chips cited across applications.
- The 2025 AI Diffusion Rule was formally rescinded in November 2026, removing model-weight controls and adding remote-access requirements for data centres and licence requirements for several Southeast Asian countries and Brazil.
- HBM and advanced DRAM exports to China have been controlled since December 2024. China is pushing domestic alternatives, including Huawei’s Ascend accelerators and CXMT memory, and reportedly steers purchases toward domestic chips.

Policy in this area changes month to month; check the current rules before any decision.

## 13.6 Market structure

- NVIDIA remains the dominant supplier of AI accelerators, with its advantage resting on full-rack systems (Vera Rubin NVL72), networking and the CUDA software ecosystem as much as on chips.
- AMD competes at rack scale with Helios and an open-standards pitch (UALink, Ultra Ethernet).
- Hyperscalers increasingly deploy in-house silicon (Google TPU, AWS Trainium, Microsoft Maia, Meta MTIA) for cost and supply security, usually alongside NVIDIA GPUs.
- Client AI is led by Apple, Qualcomm, Intel, AMD and MediaTek, competing on NPU performance per watt and memory bandwidth.

## 13.7 Risks to watch

1. Geographic concentration: most leading-edge logic and advanced packaging is in Taiwan.
2. HBM and packaging supply: limits shipments regardless of chip demand.
3. Electricity: grid connections and generation for gigawatt campuses (Chapter 12).
4. Policy volatility: export controls, tariffs and licensing conditions.
5. Single-supplier tools: EUV lithography from ASML alone.

## Sources for the 2026 hardware figures in this book

- NVIDIA. Vera Rubin NVL72 product page; GB300 NVL72 product page (both read December 2026).
- NVIDIA (5 January 2026). NVIDIA Kicks Off the Next Generation of AI With Rubin. Press release.
- Tom’s Hardware (17 November 2025). Nvidia’s Vera Rubin platform in depth. Tom’s Hardware (23 July 2026). AMD takes the wraps off its Instinct MI455X. Tom’s Hardware (29 December 2025). TSMC begins volume production of 2nm-class chips.
- AMD (2025). AMD Instinct MI350 Series and Beyond. AMD blog.
- Google Cloud. TPU7x (Ironwood) documentation.
- AWS. Amazon EC2 Trn3 instance page.
- Qualcomm. Snapdragon AR1+ Gen 1 and Snapdragon 8 Elite Gen 5 product pages; X2 Elite announcement (via 9to5Google, 24 September 2025).
- Apple Newsroom (15 October 2025). Apple unleashes M5.
- Intel Newsroom (2026). Introducing Panther Lake by the numbers.
- Meta (17 September 2025). Meta Ray-Ban Display blog post.
- TrendForce (10 August 2026). Samsung’s HBM4 yield reportedly hits 80%.
- Congressional Research Service (December 2026). U.S. Export Controls and China: Advanced Semiconductors, R48642.
