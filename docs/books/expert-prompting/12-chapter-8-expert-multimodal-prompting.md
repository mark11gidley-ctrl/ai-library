# Chapter 8: Expert multimodal prompting


PAW Ch. 10 covered the basics of prompting with images, audio and documents: describe the task, point at what matters, and know the common weaknesses. At expert level, multimodal work is mostly about controlling what the model actually receives. An image is resized and cut into patches before the model sees it; a video becomes a handful of frames; a PDF may become text, images or both. Most multimodal failures are failures of that conversion, not of the model's reasoning, and they are fixed in your preprocessing code rather than in your words.

## 8.1 What the model receives

Vision models convert an image into a grid of patches, each of which becomes a token. As of December 2026, Anthropic's documentation gives the estimate *tokens = ⌈width / 28⌉ × ⌈height / 28⌉*, so a 1,000 × 1,000 image costs about 1,296 tokens. Images larger than a model tier's limits are scaled down: for most models the limits are 1,568 pixels on the long edge and 1,568 visual tokens, and for the newest high-resolution tier 2,576 pixels and 4,784 tokens. The same page recommends placing images before the text that refers to them where the use case allows ([Anthropic: vision](https://platform.claude.com/docs/en/build-with-claude/vision)). Other vendors use different patch sizes and limits, but every vendor resizes, so every vendor has the same problem: detail that is legible to you may be a few pixels high to the model.

## 8.2 Resolution is a budget decision

The listing takes a scanned A4 page at 300 dpi and works out what the model receives under the documented limits, then compares an alternative: cutting the page into four horizontal strips and sending each separately.

```python
from math import ceil

def tokens(w, h):
    """Documented estimate: one visual token per 28x28-pixel patch."""
    return ceil(w / 28) * ceil(h / 28)

def fit(w, h, max_edge, max_tokens):
    """Scale down (keeping aspect ratio) until both the long-edge limit and the
    token cap are met: an approximation of how oversize images are resized."""
    s = min(1.0, max_edge / max(w, h))
    while tokens(int(w * s), int(h * s)) > max_tokens:
        s *= 0.99
    return int(w * s), int(h * s)

def text_height_after(px_text, w, new_w):
    return px_text * new_w / w

# A scanned A4 page at 300 dpi; body text is about 35 px tall, footnotes 22 px.
W, H = 2480, 3508
for tier, edge, cap in (("standard", 1568, 1568), ("high-res", 2576, 4784)):
    w, h = fit(W, H, edge, cap)
    print(f"{tier:8s} whole page -> {w}x{h}, {tokens(w, h):,} tokens, "
          f"footnote text ~{text_height_after(22, W, w):.0f} px tall")

# Alternative: send the page as four horizontal strips, each fitted separately.
w, h = fit(W, H // 4, 1568, 1568)
print(f"standard 4 strips   -> each {w}x{h}, {4 * tokens(w, h):,} tokens total, "
      f"footnote text ~{text_height_after(22, W, w):.0f} px tall")
```

Output:

```text
standard whole page -> 915x1295, 1,551 tokens, footnote text ~8 px tall
high-res whole page -> 1614x2283, 4,756 tokens, footnote text ~14 px tall
standard 4 strips   -> each 1567x554, 4,480 tokens total, footnote text ~14 px tall
```

Sent whole to a standard-tier model, the page is shrunk to about 915 pixels wide, and 22-pixel footnotes become about 8 pixels tall: too small to read reliably. The high-resolution tier keeps them at about 14 pixels for roughly 4,800 tokens. Cutting the page into four strips gets the same legibility on the standard tier for a similar token cost. (The resizing function approximates the documented limits; check the real dimensions your provider reports.)

The general rules:

- **Know the smallest detail that matters** (footnote text, a chart's axis labels, a serial number) and make sure it arrives at a legible size, roughly 12 pixels or more for text as a starting point to test.
- **Crop before you scale.** If only one region matters, send that region at full resolution rather than the whole image shrunk.
- **Tile large documents**, with a small overlap between tiles so that lines are not cut in half, and tell the model the tile's position ("strip 2 of 4, top to bottom").
- **Use text when text exists.** If a PDF has a text layer, extract it and send text plus page images only where layout or figures matter. Text is cheaper and more exact than pixels.

## 8.3 Grounding: pointing at things

Asking a model "click the blue button" or "which cell contains the total?" requires it to locate something. Models are better at recognising than at producing precise coordinates. [Yang et al. (2023)](https://arxiv.org/abs/2310.11441) introduced *Set-of-Mark* prompting: overlay numbered marks on image regions (found by a segmentation model) and ask the model to answer with mark numbers. In a zero-shot setting this let GPT-4V outperform a fully fine-tuned model on a referring-expression benchmark.

The idea generalises. Whenever you can enumerate the candidate regions in code (the elements of a web page, the rows of a table, the boxes from an object detector), label them visibly and ask for labels rather than coordinates. You turn a hard regression problem into an easy multiple-choice one, and the answer is trivially checkable. For screen-driving agents, pair each screenshot with a structured list of the labelled elements, so the model can reason over both.

## 8.4 Documents and charts: transcribe, then reason

Reading a chart and computing from it are two different skills, and mixing them in one step hides which one failed. A reliable pattern:

1. **Transcribe.** Ask the model to extract the relevant values into a table, with the units and the source location (axis, legend entry, page and row), and to mark any value it cannot read clearly.
2. **Check.** Validate the transcription in code where you can: totals that should sum, dates in range, units consistent.
3. **Reason.** Compute or answer from the transcribed table, in text, ideally in code.

This is the multimodal form of the quote-then-answer pattern (PAW Ch. 7) and of fixing deterministic steps in code (AP Ch. 1). It also makes errors visible: a wrong answer can be traced to a misread value or a reasoning slip.

## 8.5 Audio and video

Video is usually sampled into frames, and audio into a transcript or audio tokens. Each conversion loses something:

- **Frame sampling misses short events.** A one-second action in a video sampled every five seconds is invisible. If events are short, sample more densely around candidate moments (from scene-change detection or the transcript) rather than uniformly.
- **Transcripts lose tone and overlap.** If the task depends on who spoke, how, or when, keep speaker labels and timestamps in the transcript and say so in the prompt.
- **Long media exceeds context.** Apply the map-reduce pattern (AP Ch. 6): analyse segments with a fixed template, then combine.

Always include timestamps or frame numbers in the model's answers so that a person can check them against the source.

## 8.6 Images can carry instructions

Text in an image is read like any other text, including text that tries to give instructions: a sign in a photo, a line on a scanned letter, a comment hidden in a screenshot. PAW Ch. 10 introduced this; Chapter 10 of this book treats all untrusted content the same way, whatever its modality. In design terms, an image from a user or the web is untrusted input, and an agent that acts on screenshots needs the same controls on its actions as one that acts on web pages.

## 8.7 Evaluating multimodal prompts

Multimodal test sets need two extra dimensions beyond the usual cases:

- **Input quality.** Include blurred, rotated, low-contrast, cropped and compressed versions of real inputs, at the resolutions your users actually send.
- **Resolution sweep.** Run the test set at several preprocessing settings (whole page, tiles, high-resolution tier) and plot accuracy against token cost. The best setting is usually obvious once plotted, and it is rarely the default.

## Worked example: invoices with tiny print

An accounts-payable system extracts line items from scanned invoices. Totals are right 97% of the time, but tax registration numbers, printed in small type at the foot of the page, are right only 71% of the time.

- **Measure what arrives.** The invoices are scanned at 300 dpi and sent whole; after resizing, the footer type is about 7 pixels tall.
- **Change the preprocessing, not the prompt.** The pipeline sends the whole page for layout and line items, plus a full-resolution crop of the bottom 15% of the page for the footer, labelled "footer crop of the same invoice".
- **Validate in code.** Registration numbers are checked against the country's format and checksum; failures are re-read from a higher-resolution crop, then routed to a person.
- **Result.** On 800 held-out invoices, registration-number accuracy rises to 98.6%, at a token cost increase of 18%.

The numbers are illustrative; measuring the pixel size of the detail that matters is the step teams most often skip.

## Exercises

**8.1** Using the Section 8.2 listing, find the smallest number of horizontal strips for which footnote text arrives at least 12 pixels tall on the standard tier. What is the token cost?

**8.2** Design a Set-of-Mark style prompt for an agent that must choose which row of an on-screen table to edit. What do you overlay, what do you put in the text, and how do you check the answer?

**8.3** A meeting-analysis tool samples one video frame every 10 seconds and misses when a presenter briefly shows a key slide. Propose two changes to the sampling strategy and how you would test them.
