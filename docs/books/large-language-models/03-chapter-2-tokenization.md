# Chapter 2. Tokenization


A model never sees text; it sees a sequence of integer token ids drawn from a fixed vocabulary, typically 32,000 to 256,000 entries. The tokenizer that produces those ids is trained before the model and frozen with it, and its choices quietly shape cost, multilingual fairness, arithmetic and spelling ability.

## 2.1 Why subwords

Word-level vocabularies cannot cover rare words, names, typos or code, and need an “unknown” token. Character-level or byte-level sequences cover everything but are 3 to 5 times longer, which multiplies attention cost and makes each prediction carry less meaning. Subword tokenization is the compromise: frequent words become single tokens, rare words split into reusable pieces (“unbelievably” → “un”, “believ”, “ably”).

## 2.2 Byte-pair encoding (BPE)

BPE, adapted for neural translation by [Sennrich et al. (2015)](https://arxiv.org/abs/1508.07909), builds a vocabulary by repeatedly merging the most frequent adjacent pair of symbols.

1. Start with a vocabulary of base symbols (characters, or the 256 byte values).
2. Count every adjacent pair in the training corpus.
3. Merge the most frequent pair into a new symbol and record the merge.
4. Repeat until the vocabulary reaches the target size.

At encoding time, the recorded merges are replayed in order on new text.

**Worked example.** Take the corpus “low low low lower newest newest”, with word boundaries kept. Starting from characters, the pair (l, o) occurs 4 times, as does (o, w), so the first merge creates “lo” (ties broken by order), then “low” (4 times). Several pairs from “newest” now tie at 2 occurrences; if the tie-break rule picks (e, s) and then (es, t), the next merges produce “es” then “est”. After four merges, “low” is one token, “lower” is “low” + “e” + “r”, and “newest” is “n” + “e” + “w” + “est”. A real tokenizer performs tens of thousands of such merges on terabytes of text.

**Byte-level BPE**, used since GPT-2, starts from the 256 byte values instead of Unicode characters, so any string, in any script, can be encoded with no unknown token. A pre-tokenization step first splits text with a regular expression (on spaces, punctuation and digits) so merges do not cross word boundaries in unhelpful ways.

## 2.3 WordPiece and Unigram

WordPiece, used by BERT, is similar to BPE but chooses the merge that most increases the likelihood of the training data rather than the most frequent pair. The Unigram language model of [Kudo (2018)](https://arxiv.org/abs/1804.10959) works in the opposite direction: it starts with a large candidate vocabulary and prunes the pieces whose removal least reduces corpus likelihood. Unigram can sample different segmentations of the same word during training (subword regularization), which improves robustness. [SentencePiece (Kudo and Richardson, 2018)](https://arxiv.org/abs/1808.06226) implements BPE and Unigram directly on raw text, treating the space as an ordinary symbol, which makes it language-independent.

## 2.4 Design choices and their consequences

| Choice | Trade-off |
| --- | --- |
| Vocabulary size | Larger vocabularies shorten sequences (cheaper attention, longer effective context) but enlarge the embedding and output matrices and leave rare tokens undertrained |
| Training corpus mix | A tokenizer trained mostly on English splits other languages into more tokens, so the same content costs more and uses more context in those languages |
| Digit handling | Splitting numbers into single digits (or fixed groups of three) makes arithmetic far more learnable than arbitrary multi-digit chunks |
| Whitespace and code | Dedicated tokens for runs of spaces and tabs make code much cheaper to represent |
| Special tokens | Markers such as beginning-of-text, end-of-turn and role tags structure chat formats and must never be producible from user text |

## 2.5 Known pitfalls

- **Spelling and character tasks.** A model that sees “strawberry” as one or two tokens has no direct view of its letters, which is why counting characters was a famous failure.
- **Glitch tokens.** Tokens that were frequent in the tokenizer’s corpus but nearly absent from the model’s training data (for example, usernames scraped from a single forum) get poorly trained embeddings and can trigger erratic outputs.
- **Tokenization drift.** A leading space changes the token (“ Hello” and “Hello” differ), which matters for prompting and for evaluation code that compares strings.
- **Cost inequity.** Pricing and context limits are per token, so languages that tokenize poorly pay more for the same meaning.

## 2.6 Beyond fixed tokenizers

Research continues on removing the tokenizer. Byte-level models avoid it entirely but must process longer sequences. Hierarchical designs group bytes into dynamically sized patches; Meta’s [Byte Latent Transformer (Pagnoni et al., 2024)](https://arxiv.org/abs/2412.09871) sizes patches by the entropy of the next byte, spending more computation where text is hard to predict, and matched tokenized models at the scales tested. As of late 2026, production frontier models still use subword tokenizers.

## Key takeaways

The tokenizer fixes the model’s units of perception. Its vocabulary size, training mix and digit rules have measurable effects on cost, multilingual quality and symbolic reasoning, and many “reasoning” failures on spelling or arithmetic are tokenization artifacts.
