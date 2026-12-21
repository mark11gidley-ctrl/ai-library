# Chapter 10. Data Versioning, Pipelines and Documentation


If you cannot say exactly which data trained a model, you cannot reproduce it, debug it, delete someone’s data from it, or defend it to a regulator. Versioning, lineage and documentation turn a pile of files into an accountable asset.

## 10.1 Versioning

A dataset version must be **immutable** (a version never changes after release), **addressable** (a short identifier you can record in a training run) and **reconstructable** (you can rebuild it from raw sources and pipeline code).

Content addressing gives all three cheaply: hash every file, then hash the sorted list of file hashes to get a dataset identifier.

```python
import hashlib, json, pathlib

def build_manifest(root):
    root_path = pathlib.Path(root)
    files = {}
    for p in sorted(root_path.rglob("*")):
        if p.is_file() and p.name != "MANIFEST.json":
            h = hashlib.sha256()
            with open(p, "rb") as f:
                for chunk in iter(lambda: f.read(1 << 20), b""):
                    h.update(chunk)
            files[str(p.relative_to(root_path))] = {"sha256": h.hexdigest(), "bytes": p.stat().st_size}
    # Any change to any file yields a new dataset ID
    dataset_id = hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()[:16]
    return {"dataset_id": dataset_id, "files": files}
```

On a two-file test dataset this returned `b27ee573af5fbb9f`; appending one line to one file changed it to `d34d6689b56898f7`. Write the manifest next to the data and record the dataset ID in every training run’s metadata.

Tooling, by need:

| Need | Common tools |
| --- | --- |
| Version files alongside code | DVC, Git LFS |
| Branch and commit on object storage | lakeFS |
| Versioned tables with time travel | Delta Lake, Apache Iceberg, Apache Hudi |
| Versioned shared datasets | Hugging Face Hub dataset revisions |
| Experiment tracking that records dataset IDs | MLflow, Weights & Biases |

## 10.2 Pipelines and lineage

Build datasets with code, never by hand. A good data pipeline is:

- **Declarative and versioned:** every step, parameter and filter threshold in version control.
- **Deterministic:** fixed seeds and stable sharding, so a rerun produces the same output.
- **Incremental and restartable:** each stage writes outputs and a removal log, so one changed filter does not force a full rerun.
- **Tested:** schema and quality checks (Chapter 8) fail the run on violation.
- **Lineage-tracked:** each record can be traced to its raw source and the pipeline version that processed it. The OpenLineage standard and orchestrators such as Airflow, Dagster and Prefect support this.

Lineage is what makes deletion possible. When a person exercises a right to erasure, or a license ends, you must find every derived dataset, and ideally every model, that used the affected records. Keep a per-record source identifier through every stage.

## 10.3 Documentation

Documentation records what a dataset is for, how it was made and where it fails, for people who were not in the room.

- **Datasheets for Datasets** ([Gebru et al., 2021](https://arxiv.org/abs/1803.09010)) pose questions in seven sections: motivation, composition, collection process, preprocessing and labeling, uses, distribution, and maintenance.
- **Data Statements** ([Bender and Friedman, 2018](https://aclanthology.org/Q18-1041/)) focus on language data: speaker demographics, dialects, speech situation and annotator background.
- **Data Cards** ([Pushkarna, Zaldivar and Kjartansson, 2022](https://arxiv.org/abs/2204.01075)) are structured summaries designed for many audiences, developed at Google.
- **Croissant** is a machine-readable metadata format for ML datasets from MLCommons, with a Responsible AI extension for provenance and use limits ([MLCommons](https://mlcommons.org/working-groups/data/croissant/)).

Documentation gaps have real costs. The Data Provenance Initiative ([Longpre et al., 2023](https://arxiv.org/abs/2310.16787)) audited more than 1,800 text datasets and found licenses omitted on widely used hosting sites for over 70% of them, with error rates over 50% where licenses were listed. Practitioners using those labels at face value could be breaking the actual terms.

## 10.4 A minimum dataset card

Every dataset you release, internally or publicly, should answer at least these questions:

| Section | Questions |
| --- | --- |
| Identity | Name, dataset ID, version, owners, contact, date |
| Purpose | What it was built for; uses it is *not* suitable for |
| Composition | Record types, counts per split, languages, label set, known gaps |
| Sources | Where each part came from, collection dates, license or consent basis per source |
| Processing | Pipeline version, filters applied and what share each removed |
| Labeling | Guidelines version, workforce, agreement statistics |
| Audits | Quality, coverage, bias and contamination results (Chapters 8 and 9) |
| Personal data | What personal data is present, protections applied, retention and deletion process |
| Maintenance | Update schedule, how to report problems, deprecation policy |

## 10.5 Documentation and regulation

Regulators increasingly require dataset documentation. The EU AI Act requires providers of general-purpose AI models to publish a summary of their training content using the European Commission’s template, and requires data governance and documentation for high-risk systems (Article 10). Chapter 12 gives the dates as amended in 2026. A good dataset card plus lineage records is most of the evidence such rules ask for.

## Summary

- Make dataset versions immutable, addressable and reconstructable; content hashing does this cheaply.
- Build datasets with tested, deterministic, lineage-tracked pipelines; lineage is what makes deletion possible.
- Document every dataset with a card covering purpose, sources, processing, labeling, audits, personal data and maintenance.

## Exercises

1. Extend `build_manifest` to record the pipeline’s Git commit and the time of build.
2. Write a dataset card for a dataset you use, following the table in 10.4. Which questions could you not answer?

## Reading list

- Gebru et al. (2021), *Datasheets for Datasets*, Communications of the ACM.
- Bender and Friedman (2018), *Data Statements for Natural Language Processing*, TACL.
- Pushkarna, Zaldivar and Kjartansson (2022), *Data Cards: Purposeful and Transparent Dataset Documentation for Responsible AI*, FAccT.
- Longpre et al. (2023), *The Data Provenance Initiative: A Large Scale Audit of Dataset Licensing and Attribution in AI*.
