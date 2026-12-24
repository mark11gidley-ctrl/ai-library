# Chapter 10: Images, audio and other modalities


The principles of earlier chapters carry over to images, audio and video: say exactly what you want examined or produced, give context, and specify the output. The differences lie in each modality’s known weaknesses, which your prompts should work around and your evaluations should test.

## 10.1 Prompting with images as input

Most frontier models accept images alongside text. They read screenshots, charts, handwriting, diagrams, photos and scanned documents. Good practice:

- **Say what the image is and what to look for.** “This is a photo of an electricity meter. Read the five-digit number in the black window” beats “What does this say?”
- **Put images before the question** in the message. Several vendor guides recommend this ordering, and it mirrors the long-document advice in Chapter 7.
- **Label multiple images.** “Image 1 is the floor plan; Image 2 is the photo of the kitchen.” Then refer to them by label.
- **Ask for a description before analysis** on complex images: “First list what you see in the chart: axes, units, series and the range of each. Then answer the question.” This surfaces misreadings before they become wrong conclusions.
- **Use adequate resolution.** Small text in a downscaled screenshot is a common cause of errors. Crop to the relevant region where you can.

## 10.2 Known weaknesses of vision models

Vision ability has improved quickly, but these remain common failure areas. Test them for your use case:

| Weakness | Mitigation |
| --- | --- |
| Counting many similar objects | Ask the model to enumerate items with positions; verify on samples |
| Precise spatial relations and measurement | Do not rely on pixel-level estimates; use dedicated tools |
| Very small or low-contrast text | Crop and enlarge; use OCR as a cross-check |
| Reading exact values from charts | Ask for estimates with stated uncertainty; use source data when it exists |
| Inventing plausible details | Ask “if it is not visible, say so”; ask for what is visible before inference |

## 10.3 Prompting image generators

Image generation models turn a text description into a picture. Modern ones follow natural-language descriptions well, so describe the image as you would brief a photographer or illustrator:

1. **Subject:** what is in the picture, with specifics. “A red-brick terraced house with a blue front door” not “a house”.
2. **Setting and composition:** where, what is in the foreground and background, camera angle, framing.
3. **Style and medium:** photograph, watercolour, flat vector illustration, 3D render; the era or mood.
4. **Light and colour:** “soft morning light from the left”, “muted earth tones”.
5. **Format:** aspect ratio and intended use (“a 16:9 banner with empty space on the right for a headline”).
6. **Text in the image:** quote it exactly. Text rendering has improved but should still be checked letter by letter.

Iterate by editing rather than rewriting from scratch: many current tools support follow-up instructions such as “keep everything, but make it dusk.” Older diffusion-model interfaces use **negative prompts** (a separate field listing what to exclude); newer conversational image models usually take exclusions as ordinary instructions.

Respect the rules on likenesses and intellectual property: do not prompt for real people in fabricated situations, and do not ask for copies of specific artworks, logos or characters. Describe an original style in your own words instead.

## 10.4 Audio: transcription and speech

- **Transcription.** Speech-to-text systems often accept a text prompt or vocabulary list that guides spelling of names, jargon and acronyms; OpenAI’s Whisper API, for example, accepts a prompt for this purpose. Supply product names, speaker names and expected terms.
- **Post-processing transcripts.** Use a text model to clean filler words, label speakers or summarize, with the same care as any long-document task. Tell it the transcript may contain recognition errors, so it does not treat odd words as facts.
- **Writing for speech.** When output will be spoken by a text-to-speech system or a voice assistant, say so and explain why: no Markdown, no symbols, no URLs read aloud, short sentences, numbers written as they should be spoken. This is the example Anthropic’s guide uses to show how a reason improves compliance ([Anthropic docs](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/use-xml-tags)).

## 10.5 Video and documents

Video-capable models usually sample frames at intervals, so very short events can be missed. Ask about time ranges explicitly (“between 01:20 and 01:40”) and check whether your provider documents its frame rate. For PDFs, models may receive extracted text, page images or both, depending on the API. Tables and figures are better preserved when pages are sent as images; long text is cheaper as extracted text.

## 10.6 Multimodal injection

Text inside an image is still text the model reads. A screenshot, a photographed sign or a document scan can contain instructions aimed at the model. OWASP’s description of prompt injection explicitly includes instructions hidden in images and other non-text inputs ([OWASP summary](https://securityboulevard.com/2026/03/the-owasp-top-10-for-llm-applications-2025-explained-simply/)). Apply the defences in Chapter 14 to images from untrusted sources.

## Worked example: reading a chart

**Before.**

```text
[image]
What's the trend?
```

The model describes a general upward trend and invents a precise growth rate.

**After.**

```text
[image: Figure 3 from our quarterly report]

This is a line chart of monthly active users for our two apps in 2026.

1. First, describe the chart: axis labels and units, the series shown,
   and the approximate value of each series in January and December.
2. Then describe the trend for each app in two sentences.
3. If any value is hard to read, say so rather than estimating
   precisely. Do not calculate growth rates from values you estimated
   from the image.
```

The revision states what the image is, asks for a description that exposes misreadings, and prevents false precision.

## Exercises

**10.1** Write an image-generation prompt for a website hero image for a small bicycle repair shop, including composition and space for text.

**10.2** Rewrite “Summarize this for our voice assistant” so the output works well when read aloud.

**10.3** A model counts 46 cars in a car-park photo that contains 52. Suggest two prompt changes and one process change.
