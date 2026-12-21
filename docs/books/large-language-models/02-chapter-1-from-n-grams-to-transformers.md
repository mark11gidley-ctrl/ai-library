# Chapter 1. From n-grams to transformers


Every language model, from a 1990s trigram table to a frontier system, does one thing: it assigns a probability to the next token given the ones before it. What changed over thirty years is how much context the model can use and how well it generalizes to sequences it has never seen.

## 1.1 The objective that never changed

By the chain rule of probability, the probability of a sequence factors into next-token predictions:

$$
p(x_1, \dots, x_T) = \prod_{t=1}^{T} p(x_t \mid x_{<t})
$$


A model is trained to minimize the average negative log-likelihood (cross-entropy) of real text:

$$
\mathcal{L}(\theta) = -\frac{1}{T} \sum_{t=1}^{T} \log p_\theta(x_t \mid x_{<t})
$$


Perplexity is the exponential of this loss, exp(L). A perplexity of 20 means the model is, on average, as uncertain as if it were choosing uniformly among 20 tokens. Loss in nats per token, bits per byte and perplexity are three views of the same quantity; bits per byte is preferred when comparing models with different tokenizers.

## 1.2 Count-based n-gram models

An n-gram model assumes the next word depends only on the previous n − 1 words and estimates probabilities by counting: p(w | u, v) ≈ count(u, v, w) / count(u, v). The fatal problem is sparsity. Most word sequences never appear in any corpus, so raw counts assign them zero probability. Decades of work on smoothing (Katz back-off, Kneser–Ney) redistributed probability mass to unseen events, and n-gram models powered speech recognition and machine translation into the 2010s. But they cannot share statistical strength between similar contexts: seeing “the cat sat” teaches nothing about “the dog sat”.

## 1.3 Neural language models and embeddings

[Bengio et al. (2003)](https://www.jmlr.org/papers/v3/bengio03a.html) broke the sparsity barrier by mapping each word to a learned dense vector (an embedding) and predicting the next word with a neural network over the concatenated embeddings. Similar words get similar vectors, so knowledge transfers between contexts. [Mikolov et al. (2013, word2vec)](https://arxiv.org/abs/1301.3781) showed embeddings could be trained cheaply on billions of words and that they encode relations as directions (king − man + woman ≈ queen).

Recurrent networks removed the fixed window. An RNN keeps a hidden state h\_t = f(h\_\{t−1\}, x\_t) that, in principle, summarizes all prior context. In practice gradients vanish or explode over long spans; LSTMs and GRUs added gates that let information persist. [Sutskever et al. (2014)](https://arxiv.org/abs/1409.3215) used two LSTMs as an encoder–decoder for translation, compressing a whole source sentence into one vector.

## 1.4 Attention

That single vector was a bottleneck. [Bahdanau et al. (2014)](https://arxiv.org/abs/1409.0473) let the decoder look back at every encoder state and take a weighted average, with weights computed from how relevant each source position is to the current output. This is attention: a learned, content-based lookup. It improved translation of long sentences sharply, and it pointed at a radical simplification.

## 1.5 The transformer

[Vaswani et al. (2017), “Attention Is All You Need”](https://arxiv.org/abs/1706.03762) removed recurrence entirely. Every position attends to every other position in parallel, and stacked layers of self-attention plus feed-forward networks build up representations. Two properties made it dominant:

- **Parallel training.** An RNN must process token t before token t + 1. A transformer computes all positions at once, so it uses GPUs and TPUs efficiently and scales to far larger datasets.
- **Short paths.** Any two tokens are one attention step apart, so long-range dependencies are learned without passing through hundreds of recurrent steps.

The cost is that attention compares every pair of positions, which is quadratic in sequence length. Much of Chapter 5 is about living with or escaping that cost.

## 1.6 Pretraining and the scaling era

The transformer split into two families. Encoder models such as [BERT (Devlin et al., 2018)](https://arxiv.org/abs/1810.04805) were trained to fill in masked tokens and fine-tuned for classification and retrieval. Decoder models, beginning with OpenAI’s GPT (Radford et al., 2018) and GPT-2 (2019), were trained only to predict the next token. [GPT-3 (Brown et al., 2020)](https://arxiv.org/abs/2005.14165), with 175 billion parameters, showed that a large enough next-token predictor could perform new tasks from a few examples in its prompt, with no gradient updates (in-context learning).

In the same year, [Kaplan et al. (2020)](https://arxiv.org/abs/2001.08361) showed that loss falls as a smooth power law in parameters, data and compute, which turned model building into an engineering exercise in scaling (Chapter 8). [InstructGPT (Ouyang et al., 2022)](https://arxiv.org/abs/2203.02155) showed that fine-tuning on human demonstrations and preferences made models far more useful than raw size alone, and ChatGPT (November 2022) brought the result to the public (Chapter 9). From 2024 onward, reinforcement learning on verifiable tasks produced models that spend extra computation thinking before they answer (Chapter 10).

| Year | Milestone | Why it mattered |
| --- | --- | --- |
| 1990s | Smoothed n-gram models | Workable statistical language modeling |
| 2003 | Neural probabilistic LM | Learned embeddings defeat sparsity |
| 2013 | word2vec | Cheap, high-quality embeddings at scale |
| 2014 | Seq2seq and attention | End-to-end translation; content-based lookup |
| 2017 | Transformer | Parallel training, short dependency paths |
| 2018 | BERT, GPT | Pretrain once, adapt to many tasks |
| 2020 | GPT-3, scaling laws | In-context learning; predictable gains from scale |
| 2022 | InstructGPT, ChatGPT | Alignment through human feedback |
| 2024–2025 | Reasoning models | RL-trained thinking; test-time compute as a new scaling axis |

## Key takeaways

The objective is fixed; the architecture decides how well a model can use context and generalize. The transformer won because it fits parallel hardware, and everything since has been about scaling it, feeding it better data, and shaping its behavior after pretraining.
