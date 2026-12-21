# Chapter 11. Privacy


Personal data in a training set can leak through the model, so privacy has to be designed into collection, processing and training, not added at the end. Removing names is not anonymization, and a trained model can itself contain personal data.

## 11.1 Why “anonymized” data is often not anonymous

- [Sweeney (2000)](https://dataprivacylab.org/projects/identifiability/paper1.pdf) estimated that 87% of the US population was likely unique on ZIP code, sex and date of birth alone.
- [Narayanan and Shmatikov (2008)](https://doi.org/10.1109/SP.2008.33) re-identified users in the “anonymized” Netflix Prize ratings by matching them to public IMDb reviews.
- [Rocher, Hendrickx and de Montjoye (2019)](https://doi.org/10.1038/s41467-019-10933-3) estimated that 99.98% of Americans could be correctly re-identified in any dataset using 15 demographic attributes.

The lesson: any combination of ordinary attributes (quasi-identifiers) can single someone out, and unstructured text, images and audio are full of them.

## 11.2 Models leak training data

- **Extraction.** [Carlini et al. (2021)](https://arxiv.org/abs/2012.07805) extracted hundreds of verbatim training sequences from GPT-2, including names, phone numbers and email addresses. [Carlini et al. (2023)](https://arxiv.org/abs/2202.07646) found memorization grows with model size, with how often an example is duplicated, and with prompt length. [Nasr et al. (2023)](https://arxiv.org/abs/2311.17035) extracted training data from a production chat model with a simple divergence attack.
- **Membership inference.** An attacker can often tell whether a specific record was in the training set ([Shokri et al., 2017](https://arxiv.org/abs/1610.05820)), which itself reveals information, for example that someone’s record was in a hospital’s dataset.

Deduplication (Chapter 3) is one of the cheapest privacy defenses, because repeated sequences are memorized most.

## 11.3 De-identification techniques

| Technique | What it does | Limits |
| --- | --- | --- |
| Removal or masking | Deletes or replaces direct identifiers (names, emails, IDs) | Misses indirect identifiers; detectors miss some cases |
| Pseudonymization | Replaces identifiers with consistent tokens | Still personal data under the GDPR if the key exists anywhere |
| Generalization | Coarsens values (age to age band, ZIP to 3 digits) | Reduces utility; needs a target such as k-anonymity |
| k-anonymity | Every record shares its quasi-identifiers with at least k−1 others ([Sweeney, 2002](https://doi.org/10.1142/S0218488502001648)) | Vulnerable when a group shares a sensitive value; extensions such as l-diversity and t-closeness address this |
| Differential privacy | Adds calibrated noise so no single record changes outputs much | Accuracy cost; choosing epsilon is a policy decision |
| Synthetic data | Releases generated records | Not private by default (Chapter 6) |

A first-pass masker and a k-anonymity check:

```python
import re
import pandas as pd

PATTERNS = {
    "EMAIL": r"[\w.+-]+@[\w-]+\.[\w.-]+",
    "PHONE": r"(?:\+?\d{1,2}[\s.-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}",
    "SSN": r"\b\d{3}-\d{2}-\d{4}\b",
}
def mask_pii(text):
    for tag, pat in PATTERNS.items():
        text = re.sub(pat, f"[{tag}]", text)
    return text

print(mask_pii("Contact Ana at ana.lopez@example.com or (555) 201-7788. SSN 123-45-6789."))

df = pd.DataFrame({"zip3": ["021", "021", "021", "946", "946", "100"],
                   "age_band": ["30-39", "30-39", "30-39", "40-49", "40-49", "20-29"],
                   "sex": ["F", "F", "F", "M", "M", "F"],
                   "diagnosis": ["flu", "asthma", "flu", "flu", "diabetes", "asthma"]})
print("k =", df.groupby(["zip3", "age_band", "sex"]).size().min())
```

This prints `Contact Ana at [EMAIL] or [PHONE]. SSN [SSN].` and `k = 1`: the single record in ZIP prefix 100 is unique, and the name “Ana” was not masked at all. Regular expressions catch structured identifiers; names, addresses and indirect identifiers need named-entity models (for example, Microsoft’s open-source Presidio), human review of samples, and acceptance that recall will never be perfect.

## 11.4 Differential privacy

A randomized algorithm M is epsilon-differentially private if, for any two datasets D and D′ differing in one person’s data and any set of outputs S ([Dwork et al., 2006](https://doi.org/10.1007/11681878_14)):

$$
\Pr[M(D) \in S] \le e^{\varepsilon} \Pr[M(D') \in S]
$$


Smaller epsilon means stronger privacy. For a count, whose value changes by at most 1 when one person is added or removed, adding Laplace noise with scale 1/epsilon achieves epsilon-DP:

```python
import numpy as np

def dp_count(true_count, epsilon, rng):
    return true_count + rng.laplace(scale=1.0 / epsilon)

rng = np.random.default_rng(0)
for eps in (0.1, 1.0, 10.0):
    noisy = [dp_count(1000, eps, rng) for _ in range(10_000)]
    print(eps, round(np.mean(noisy), 1), round(np.std(noisy), 1))
```

The standard deviation of the released count was 14.2 at epsilon 0.1, 1.4 at epsilon 1 and 0.1 at epsilon 10: privacy is bought with accuracy. For model training, **DP-SGD** ([Abadi et al., 2016](https://arxiv.org/abs/1607.00133)) clips each example’s gradient and adds noise, giving a guarantee for the trained model as a whole. It costs accuracy, especially for small datasets and rare classes, and is most practical for fine-tuning a publicly pretrained model on private data. Large deployments include the US Census Bureau’s 2020 disclosure avoidance system.

## 11.5 Federated learning

Federated learning trains on data that never leaves users’ devices or institutions: each client computes an update locally and only updates are aggregated ([McMahan et al., 2017](https://arxiv.org/abs/1602.05629)). It reduces central collection but is not private on its own, because updates can leak data; [Zhu, Liu and Han (2019)](https://arxiv.org/abs/1906.08935) reconstructed training images from shared gradients. Combine it with **secure aggregation** ([Bonawitz et al., 2017](https://eprint.iacr.org/2017/281)), so the server sees only the sum of updates, and with differential privacy on that sum. Expect non-identically distributed client data, unreliable clients and harder debugging, because you cannot look at the data.

## 11.6 The legal frame for engineers

- **GDPR (EU and UK).** Personal data needs a legal basis for each purpose; pseudonymized data remains personal data; truly anonymous data is outside the law (Recital 26). In December 2024 the European Data Protection Board said that a model trained on personal data cannot be assumed anonymous and that legitimate interest can be a legal basis only after a documented three-step test ([EDPB Opinion 28/2024](https://www.edpb.europa.eu/our-work-tools/our-documents/opinion-board-art-64/opinion-282024-certain-data-protection-aspects_en)).
- **Pending EU changes.** The Commission’s November 2025 Digital Omnibus proposed GDPR amendments, including an express legitimate-interest basis for AI development. The Council agreed its negotiating position on [21 October 2026](https://www.consilium.europa.eu/en/press/press-releases/2026/10/21/digital-rulebook-council-agrees-position-to-simplify-data-protection-privacy-and-cyber-reporting-rules/); as of December 2026 the European Parliament had not adopted its position, so these GDPR changes are **not law**. The separate AI Omnibus, which amended the AI Act, is in force and explicitly allows processing special-category data to detect and correct bias ([European Commission](https://digital-strategy.ec.europa.eu/en/news/ai-omnibus-enters-force)).
- **United States.** No general federal privacy law; state laws such as California’s CCPA as amended by the CPRA, sector laws such as HIPAA and COPPA, and Federal Trade Commission enforcement. The FTC has required companies to delete models built on improperly obtained data, for example in its 2021 order against Everalbum ([FTC](https://www.ftc.gov/legal-library/browse/cases-proceedings/192-3172-everalbum-inc-matter)).

In practice: record the legal basis and consent scope per record, minimize what you collect, honor deletion requests through lineage (Chapter 10), and treat trained models as potentially containing personal data.

## Summary

- Quasi-identifiers make naive anonymization fail; models can memorize and leak training records.
- Combine deduplication, masking, generalization and, where accuracy allows, differential privacy.
- Federated learning reduces collection but needs secure aggregation and differential privacy to be private.
- Record legal basis per record; as of December 2026 the GDPR applies unchanged and the Omnibus amendments remain proposals.

## Exercises

1. Generalize the example table until k is at least 2. What information did you lose?
2. For epsilon = 1, how many independent counting queries can you answer before total privacy loss reaches epsilon = 10 under basic composition?

## Reading list

- Dwork and Roth (2014), *The Algorithmic Foundations of Differential Privacy*.
- Carlini et al. (2021), *Extracting Training Data from Large Language Models*, USENIX Security.
- Rocher, Hendrickx and de Montjoye (2019), *Estimating the success of re-identifications in incomplete datasets using generative models*, Nature Communications.
- Abadi et al. (2016), *Deep Learning with Differential Privacy*.
- Kairouz et al. (2021), *Advances and Open Problems in Federated Learning*.
