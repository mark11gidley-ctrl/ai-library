# Preface


AI capability is bounded by three physical quantities: how many arithmetic operations a chip can do per second, how many bytes it can move per second, and how many joules each of those costs. This book teaches you to reason with those three numbers, from a 1,000-watt data-center GPU down to a smart-glasses chip that must stay under about a watt.

## Who this book is for

- Engineers and researchers specializing in AI who need to choose hardware, estimate cost and latency, or make models run faster.
- Product builders shipping AI on phones, laptops, robots and wearables, where power and heat decide what is possible.
- Readers of the companion volumes (The AI Specialist’s Handbook, Mathematics for AI, Building AI Systems, Large Language Models in Depth) who want the hardware layer underneath.

You need comfortable algebra, basic linear algebra (matrix multiplication), and a working idea of how a neural network runs. No circuit design is assumed.

## How to use it

1. Chapters 1 to 3 are the core. Read them in order: they give you the roofline model and numeric formats that every later chapter uses.
2. Chapters 4 to 7 cover the hardware and software stack: accelerators, phone and laptop NPUs, data-center scale, and the kernels and compilers that make chips useful.
3. Chapters 8 to 11 are about efficiency and the edge: compression, small models, deployment frameworks, and wearables including AR glasses.
4. Chapters 12 to 14 widen the view: energy and environment, the 2026 chip industry, and future computing paradigms.

Each chapter ends with a summary, exercises where useful, and a reading list. Appendix A collects every formula on one page.

## Conventions

- FLOP means one floating-point operation; FLOP/s (or FLOPS) means operations per second. A multiply-accumulate (MAC) counts as 2 FLOP.
- TOPS means tera (10^12) operations per second, usually integer. Prefixes are decimal: 1 PFLOP/s = 10^15 FLOP/s. Memory capacity follows vendor usage (GB or GiB as stated).
- Vendor peak figures are labelled sparse or dense. Sparse figures assume 2:4 structured sparsity and are double the dense figure; real workloads rarely reach either.
- Worked calculations show every step so you can redo them with new numbers.

## How facts were checked

Hardware moves fast, so every 2025 to 2026 specification in this book was taken from the vendor’s own product page, datasheet, press release, or a named technical outlet, read in December 2026. Where sources disagree, both values are given and the disagreement is flagged. Classic results are cited to the original peer-reviewed paper or preprint. Estimates and rules of thumb are labelled as such. Appendix D lists what could not be fully verified.
