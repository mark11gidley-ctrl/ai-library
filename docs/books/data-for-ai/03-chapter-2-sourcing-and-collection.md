# Chapter 2. Sourcing and Collection


How you collect data fixes its ceiling: no later cleaning can add a population you never sampled, recover consent you never asked for, or restore a timestamp you never logged. Decide what you need, where it legitimately comes from, and what you will record about it before collecting a single example.

## 2.1 Start with a collection specification

Write one page before collecting. It should answer:

- **Task and unit:** what one example is (a document, a click session, a 10-second audio clip) and what the label or target is.
- **Target population:** who and what the deployed model will see. Every gap between this and your sample is a future failure.
- **Volume and budget:** how many examples, at what cost per example, by when.
- **Provenance fields:** source URL or device ID, collection time, license or consent basis, collector version.
- **Exclusions:** content you must not collect (personal data you have no basis for, minors’ data, sites that opt out).

## 2.2 Source types compared

| Source | Typical scale | Main strengths | Main risks |
| --- | --- | --- | --- |
| Web crawls | Billions of pages | Breadth, diversity, low cost per token | Quality, duplication, personal data, licensing, opt-outs |
| Licensed corpora | Thousands to millions of items | Clear rights, often high quality | Cost, narrow coverage, contract limits on use |
| Public APIs | Varies | Structured, fresh | Terms of service, rate limits, revocation |
| Sensors and devices | Continuous streams | Real-world signal, rich metadata | Calibration drift, synchronization, privacy |
| User and product data | Millions of interactions | Matches the deployment distribution | Consent, purpose limits, feedback loops |
| Human-created to order | Hundreds to millions | Exactly targeted | Cost, annotator effects (Chapter 4) |
| Synthetic | Unlimited | Cheap, controllable | Distribution shift, collapse (Chapter 6) |

## 2.3 Web crawls

Most large text corpora start from [Common Crawl](https://commoncrawl.org/), a nonprofit that has published regular web crawls since 2008. Each crawl ships in three formats: **WARC** (raw HTTP responses), **WAT** (metadata and links) and **WET** (extracted plain text). Serious pipelines start from WARC and run their own text extraction, because WET extraction keeps boilerplate and loses structure; Chapter 5 shows the measured gains.

If you run your own crawler:

- **Honor robots.txt.** The protocol was standardized as [RFC 9309](https://www.rfc-editor.org/rfc/rfc9309) in 2022. Many sites now name AI crawlers specifically, such as OpenAI’s `GPTBot` or Google’s `Google-Extended` token.
- **Identify yourself** with a descriptive user agent and a contact page.
- **Rate-limit** per host and respect `Crawl-delay` where given.
- **Record the robots.txt and terms you saw**, with a timestamp. Permissions change, and you will need to show what applied when you collected.

```python
from urllib.robotparser import RobotFileParser

robots_txt = """
User-agent: GPTBot
Disallow: /

User-agent: *
Crawl-delay: 5
Disallow: /private/
"""

rp = RobotFileParser()
rp.parse(robots_txt.splitlines())
for agent in ["GPTBot", "ExampleResearchBot"]:
    for path in ["https://example.org/articles/1", "https://example.org/private/x"]:
        print(agent, path, rp.can_fetch(agent, path))
print("crawl delay:", rp.crawl_delay("ExampleResearchBot"))
```

This prints `False` for both GPTBot paths, `True` then `False` for the research bot, and a crawl delay of 5. In production, fetch robots.txt once per host, cache it with its fetch time, and store that copy alongside your crawl.

The open web is closing. [Longpre et al. (2024)](https://arxiv.org/abs/2407.14933) audited 14,000 domains behind C4, RefinedWeb and Dolma and found that in a single year (2023 to 2024), robots.txt restrictions made about 5% of all C4 tokens, and 28% or more of tokens from the most actively maintained, critical sources, fully restricted. Counting terms-of-service restrictions, 45% of C4 was restricted. Plan for shrinking access and record permissions carefully; Chapter 12 covers the legal weight of these signals.

## 2.4 APIs and licensed data

APIs give structured, fresh data, but access is a contract. Read the terms for limits on machine learning use, storage duration, redistribution and deletion obligations. Licensed corpora (news archives, book collections, stock media, scientific publishers) offer clear rights in exchange for money and restrictions; the contract usually controls which models, products and territories may use the data and what happens at termination. Store the contract identifier with every record so you can find and remove the data if a license ends.

## 2.5 Sensors and devices

Sensor data fails in ways text does not:

- **Calibration drift:** two cameras or microphones of the same model produce measurably different data, and both change with age and temperature. Log device IDs and calibration versions.
- **Clock synchronization:** multimodal data (camera, LiDAR, IMU) is useless if timestamps disagree. Record the clock source and measured offsets.
- **Environmental coverage:** day and night, weather, geography, device models. Coverage gaps here are the main cause of field failures in perception systems.
- **Edge filtering:** on-device triggers that decide what gets uploaded silently shape your dataset. Version the trigger logic as carefully as the model.

## 2.6 User and product data

Interaction data best matches what a deployed model sees, and it carries the most obligations.

- **Design the logging up front.** Log the model input, output, model version, the user action that followed, and a pseudonymous user ID. Missing fields cannot be recovered later.
- **Purpose and consent.** Under laws such as the GDPR, data collected for one purpose cannot simply be reused for training. Record the legal basis per record (Chapter 11).
- **Feedback loops.** A recommender trained on clicks it caused learns its own biases. Keep a small randomized exploration slice so you can estimate what users would have done otherwise.
- **Implicit labels are proxies.** A click is not satisfaction and a skipped song is not dislike. Validate proxies against a small set of explicit judgments.

## 2.7 Sampling and selection bias

Every collection method selects. Crawls overrepresent English, well-linked sites and recent pages. Opt-in programs overrepresent enthusiasts. Sensor fleets overrepresent where the fleet drives. Measure your sample against the target population on the dimensions that matter (language, region, device, demographic group where lawful), and use stratified collection to fill gaps rather than hoping volume will.

## Summary

- Write a collection specification, including provenance fields, before collecting.
- Crawl politely: honor robots.txt, identify yourself, rate-limit, and archive the permissions you saw.
- Access to the open web is shrinking quickly; licensed and first-party data are growing in importance.
- User data best matches deployment but needs consent, purpose limits and protection against feedback loops.

## Exercises

1. Fetch the robots.txt of five news sites. Which AI crawlers does each block?
2. Draft the provenance schema (field names and types) for a dataset of customer-support conversations.

## Reading list

- Longpre et al. (2024), *Consent in Crisis: The Rapid Decline of the AI Data Commons*.
- IETF RFC 9309 (2022), *Robots Exclusion Protocol*.
- Sambasivan et al. (2021), *Data Cascades in High-Stakes AI*.
