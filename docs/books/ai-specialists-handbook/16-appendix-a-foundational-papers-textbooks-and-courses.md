# Appendix A: Foundational papers, textbooks and courses


These are the sources most worth your time, chosen for lasting influence and teaching value. Read the papers roughly in the order of the parts you are studying; the table runs newest first.

## A.1 Papers every AI specialist should read

| Year | Paper | Why it matters |
| --- | --- | --- |
| 2025 | [DeepSeek-R1](https://arxiv.org/abs/2501.12948), DeepSeek-AI | Open demonstration that RL with verifiable rewards produces strong reasoning |
| 2024 | [DeepSeekMath](https://arxiv.org/abs/2402.03300), Shao et al. | Introduced GRPO, now widely used for RL on language models |
| 2023 | [Direct Preference Optimization](https://arxiv.org/abs/2305.18290), Rafailov et al. | Preference tuning without a reward model or RL loop |
| 2023 | [Mamba](https://arxiv.org/abs/2312.00752), Gu and Dao | Selective state-space models for long sequences |
| 2023 | [LLaMA](https://arxiv.org/abs/2302.13971), Touvron et al. | Strong open-weight models; catalysed open research |
| 2022 | [Training language models to follow instructions (InstructGPT)](https://arxiv.org/abs/2203.02155), Ouyang et al. | The RLHF recipe behind modern assistants |
| 2022 | [Training Compute-Optimal LLMs (Chinchilla)](https://arxiv.org/abs/2203.15556), Hoffmann et al. | Revised scaling laws for data and parameters |
| 2022 | [Constitutional AI](https://arxiv.org/abs/2212.08073), Bai et al. | Alignment with AI feedback guided by principles |
| 2022 | [Chain-of-Thought Prompting](https://arxiv.org/abs/2201.11903), Wei et al. | Intermediate reasoning steps improve performance |
| 2022 | [FlashAttention](https://arxiv.org/abs/2205.14135), Dao et al. | IO-aware exact attention; a model for systems research |
| 2021 | [High-Resolution Image Synthesis with Latent Diffusion](https://arxiv.org/abs/2112.10752), Rombach et al. | The basis of Stable Diffusion |
| 2021 | [CLIP](https://arxiv.org/abs/2103.00020), Radford et al. | Contrastive image–text learning and zero-shot transfer |
| 2021 | [LoRA](https://arxiv.org/abs/2106.09685), Hu et al. | Parameter-efficient fine-tuning |
| 2020 | [Language Models are Few-Shot Learners (GPT-3)](https://arxiv.org/abs/2005.14165), Brown et al. | In-context learning at scale |
| 2020 | [Scaling Laws for Neural Language Models](https://arxiv.org/abs/2001.08361), Kaplan et al. | Predictable power-law scaling |
| 2020 | [Denoising Diffusion Probabilistic Models](https://arxiv.org/abs/2006.11239), Ho et al. | Made diffusion models practical |
| 2020 | [An Image is Worth 16x16 Words (ViT)](https://arxiv.org/abs/2010.11929), Dosovitskiy et al. | Transformers for vision |
| 2020 | [Retrieval-Augmented Generation](https://arxiv.org/abs/2005.11401), Lewis et al. | Grounding generation in retrieved documents |
| 2018 | [BERT](https://arxiv.org/abs/1810.04805), Devlin et al. | Bidirectional pretraining for language understanding |
| 2017 | [Attention Is All You Need](https://arxiv.org/abs/1706.03762), Vaswani et al. | The transformer |
| 2017 | [Proximal Policy Optimization](https://arxiv.org/abs/1707.06347), Schulman et al. | The workhorse policy-gradient algorithm |
| 2017 | [Deep RL from Human Preferences](https://arxiv.org/abs/1706.03741), Christiano et al. | Origin of learning rewards from human comparisons |
| 2016 | [Concrete Problems in AI Safety](https://arxiv.org/abs/1606.06565), Amodei et al. | Practical framing of safety problems |
| 2015 | [Deep Residual Learning (ResNet)](https://arxiv.org/abs/1512.03385), He et al. | Residual connections enable very deep networks |
| 2015 | [Human-level control through deep RL (DQN)](https://arxiv.org/abs/1312.5602), Mnih et al. | Deep RL from pixels (arXiv preprint 2013; Nature 2015) |
| 2015 | [Batch Normalization](https://arxiv.org/abs/1502.03167), Ioffe and Szegedy | Stabilized and accelerated training |
| 2014 | [Adam](https://arxiv.org/abs/1412.6980), Kingma and Ba | The default adaptive optimizer |
| 2014 | [Generative Adversarial Nets](https://arxiv.org/abs/1406.2661), Goodfellow et al. | Adversarial generative modelling |
| 2014 | [Neural Machine Translation by Jointly Learning to Align and Translate](https://arxiv.org/abs/1409.0473), Bahdanau et al. | The attention mechanism |
| 2013 | [Auto-Encoding Variational Bayes](https://arxiv.org/abs/1312.6114), Kingma and Welling | The VAE |
| 2013 | [Word2vec](https://arxiv.org/abs/1301.3781), Mikolov et al. | Learned word embeddings |
| 2012 | ImageNet Classification with Deep CNNs (AlexNet), Krizhevsky, Sutskever and Hinton, NeurIPS | Launched the deep learning era |
| 1997 | Long Short-Term Memory, Hochreiter and Schmidhuber, Neural Computation | Gated recurrent memory |
| 1986 | Learning representations by back-propagating errors, Rumelhart, Hinton and Williams, Nature | Backpropagation |

## A.2 Textbooks

**Foundations**

- Deisenroth, Faisal and Ong, *Mathematics for Machine Learning* (2020, free online).
- Boyd and Vandenberghe, *Convex Optimization* (2004, free online).
- Wasserman, *All of Statistics* (2004).

**Machine learning**

- James et al., *An Introduction to Statistical Learning* (2nd ed., Python edition 2023, free online).
- Hastie, Tibshirani and Friedman, *The Elements of Statistical Learning* (2009, free online).
- Bishop, *Pattern Recognition and Machine Learning* (2006).
- Murphy, *Probabilistic Machine Learning*, two volumes (2022, 2023, free online).

**Deep learning**

- Prince, *Understanding Deep Learning* (2023, free online).
- Bishop and Bishop, *Deep Learning: Foundations and Concepts* (2024).
- Goodfellow, Bengio and Courville, *Deep Learning* (2016, free online).
- Zhang et al., *Dive into Deep Learning* (2023, free online).

**Specialist areas**

- Sutton and Barto, *Reinforcement Learning: An Introduction* (2nd ed., 2018, free online).
- Jurafsky and Martin, *Speech and Language Processing* (3rd ed. draft, free online).
- Szeliski, *Computer Vision: Algorithms and Applications* (2nd ed., 2022, free online).
- Barocas, Hardt and Narayanan, *Fairness and Machine Learning* (2023, free online).
- Russell and Norvig, *Artificial Intelligence: A Modern Approach* (4th ed., 2020): the broad survey of AI beyond machine learning, including search, planning, logic and knowledge representation.

**Engineering**

- Huyen, *Designing Machine Learning Systems* (2022) and *AI Engineering* (2025).

## A.3 Courses (all with free materials online)

| Course | Provider | Covers |
| --- | --- | --- |
| MIT 18.06 Linear Algebra | MIT OpenCourseWare | Linear algebra (Gilbert Strang) |
| CS229 Machine Learning | Stanford | Classical ML with mathematical depth |
| Machine Learning Specialization | DeepLearning.AI / Stanford Online | Beginner-friendly ML |
| Practical Deep Learning for Coders | fast.ai | Top-down, code-first deep learning |
| Neural Networks: Zero to Hero | Andrej Karpathy | Building networks and a GPT from scratch |
| CS231n | Stanford | Deep learning for computer vision |
| CS224N | Stanford | Natural language processing with deep learning |
| CS336 Language Modeling from Scratch | Stanford | Building and training LLMs end to end |
| CS285 Deep Reinforcement Learning | UC Berkeley | Deep RL (Sergey Levine) |
| Deep RL Course | Hugging Face | Hands-on RL |
| Full Stack Deep Learning | FSDL | Shipping ML products |
| AI Safety Fundamentals | BlueDot Impact | Alignment and governance |

## A.4 Staying current

- **Preprints:** arXiv (cs.LG, cs.CL, cs.CV, cs.AI), with Semantic Scholar or Connected Papers for citation graphs.
- **Conferences:** NeurIPS, ICML, ICLR, ACL, EMNLP, CVPR, ICCV.
- **Reports:** the Stanford AI Index (annual), the *International AI Safety Report* (second edition, February 2026, [internationalaisafetyreport.org](https://internationalaisafetyreport.org/)) and Epoch AI’s data on compute and model trends.
- **Model documentation:** model cards and system cards from labs, which often contain the best available evaluation detail.
