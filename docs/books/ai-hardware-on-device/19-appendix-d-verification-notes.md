# Appendix D. Verification notes


What was checked: all 2025 to 2026 hardware specifications, product facts, energy statistics and policy facts were taken from pages opened in December 2026 and listed at the end of Chapter 13. Classic papers are cited from the literature by author, title, venue and year; they were not each re-opened during writing, so confirm page and volume numbers before formal citation.

Items that are derived, disputed or estimated:

1. GB300 per-GPU figures are derived by dividing NVIDIA’s NVL72 rack totals by 72 and halving sparse values; NVIDIA’s page lists only rack totals.
2. NVIDIA Rubin: the product page lists 19.2 TB/s HBM4 bandwidth and 3 TB/s NVLink per GPU (216 TB/s per rack); the January 2026 press release cited 3.6 TB/s per GPU (260 TB/s per rack), and earlier press reports gave other HBM4 bandwidths. This book uses the product page and flags the difference.
3. Trainium3 per-chip FP8 throughput is derived from the 144-chip UltraServer total.
4. Rack power on the order of 100 kW for Blackwell-generation racks is an approximate industry figure, not a vendor specification.
5. Wearable battery capacities, the roughly 1 W sustained heat budget for glasses, the 20 ms motion-to-photon target and the Chapter 11 power budget are planning estimates and rules of thumb; Meta has not published Ray-Ban Display’s component power budget or field of view in degrees.
6. Skin-contact temperature limits should be checked against the current edition of IEC 62368-1 for your product class.
7. The energy-per-operation table (Chapter 1) is for a 45 nm process; absolute values are lower on modern nodes.
8. HBM yields and market shares are analyst reports (TrendForce), not company disclosures. Export-control figures such as the number of approved chips are as reported by the Congressional Research Service.
9. Vendor performance and efficiency claims (for example AWS’s 4× performance per watt for Trainium3, Google’s per-prompt energy) are the vendors’ own and were not independently verified.

Hardware and policy change quickly. Treat every 2026 figure as a snapshot as of 19 December 2026.
