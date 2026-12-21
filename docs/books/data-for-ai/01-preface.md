# Preface


Models are built from data, and most of the work, cost and risk in a real AI project sits in the data. This book teaches how to collect, clean, label, curate, audit, document, protect and license the data that AI systems learn from, at every scale from a spreadsheet to a multi-trillion-token pretraining corpus.

## Who this book is for

- Students and engineers specializing in AI who already know basic machine learning and want to become the person who can be trusted with a dataset.
- Researchers who need rigorous evaluation sets and want to avoid contamination and leakage.
- Product, policy and legal readers who need to understand what data decisions commit an organization to.

You should be comfortable with Python, basic probability and the train/validation/test idea. The companion *Mathematics for AI* workbook covers the math used here; *Building AI Systems* covers serving and operations; *AI Safety and Governance* covers the regulatory picture in breadth. This book stays on the data itself.

## How the book is organized

1. **Foundations (Chapters 1 to 2):** why data dominates outcomes and where data comes from.
2. **Making data usable (Chapters 3 to 4):** cleaning, deduplication, filtering and labeling.
3. **Data for large models (Chapters 5 to 7):** pretraining corpora, synthetic data, and data for fine-tuning and preference learning.
4. **Trustworthy data (Chapters 8 to 10):** quality and bias audits, contamination and leakage, versioning and documentation.
5. **Obligations (Chapters 11 to 12):** privacy, licensing, copyright and consent.
6. **Modalities (Chapter 13):** what changes for code, images, audio, video, tabular, time series and robotics data.

Each chapter ends with a summary, exercises and a reading list. The appendices hold checklists you can copy into real projects, a glossary and the full reference list.

## Conventions

- **Code** is Python 3.10 or later. Snippets use only the standard library or widely used packages (NumPy, scikit-learn, pandas, datasketch) and were run before inclusion unless marked *sketch*.
- **Citations** name real, published work. Where a claim rests on news reporting or a source I could not open, it is marked **\[unverified\]** or **\[news report\]**.
- **Legal content** describes the situation as of December 2026. It is an orientation for engineers, not legal advice, and the law in this area changes month to month.
- **Numbers** about specific datasets (token counts, sizes) are taken from the papers that released them and are dated by that paper.
