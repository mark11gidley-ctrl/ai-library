# Part IV: Deep learning fundamentals


Deep learning stacks simple differentiable layers into networks that learn their own features from raw data, and a handful of ideas (backpropagation, good initialization, normalization, residual connections and adaptive optimizers) make training them reliable. The 2012 AlexNet result (Krizhevsky, Sutskever and Hinton, *ImageNet Classification with Deep Convolutional Neural Networks*, NeurIPS 2012) marks the start of the modern era.

## 1. Neural networks and backpropagation

A multilayer perceptron computes h\_1 = φ(W\_1 x + b\_1), h\_2 = φ(W\_2 h\_1 + b\_2) and so on, where φ is a nonlinear activation. Without the nonlinearity, any stack of layers collapses to a single linear map.

**Backpropagation** (Rumelhart, Hinton and Williams, *Learning representations by back-propagating errors*, Nature, 1986) applies the chain rule layer by layer from the loss backwards. For a layer z = Wh + b with activation a = φ(z), the error signal flows as:

$$
\delta^{(l)} = \big( (W^{(l+1)})^{\top} \delta^{(l+1)} \big) \odot \phi'(z^{(l)}), \qquad \frac{\partial L}{\partial W^{(l)}} = \delta^{(l)} \, (h^{(l-1)})^{\top}
$$


Implement this once by hand for a two-layer network and check it against numerical gradients. After that, trust autodiff.

## 2. Activation functions

| Activation | Formula (informal) | Where it is used |
| --- | --- | --- |
| ReLU | max(0, z) | Default for CNNs and MLPs |
| GELU | z · Φ(z), Φ the Gaussian CDF | BERT, GPT-family transformers |
| SiLU / Swish | z · σ(z) | Vision and language models |
| SwiGLU | Gated linear unit with Swish gate | Feed-forward blocks of most modern LLMs (Shazeer, arXiv:2002.05202) |
| Sigmoid | 1 / (1 + e^\{−z\}) | Binary outputs, gates |
| Softmax | e^\{z\_k\} / Σ\_j e^\{z\_j\} | Multi-class outputs, attention weights |
| Tanh | (e^z − e^\{−z\}) / (e^z + e^\{−z\}) | Older RNNs |

## 3. Making deep networks trainable

- **Initialization.** Xavier/Glorot (Glorot and Bengio, AISTATS 2010) and He initialization (He et al., arXiv:1502.01852) keep activation variance stable across layers so signals neither vanish nor explode.
- **Normalization.** Batch normalization (Ioffe and Szegedy, arXiv:1502.03167) for CNNs; layer normalization (Ba et al., arXiv:1607.06450) and RMSNorm (Zhang and Sennrich, arXiv:1910.07467) for transformers.
- **Residual connections.** Adding the input to a block’s output, y = x + F(x), lets gradients flow through hundreds of layers (He et al., *Deep Residual Learning for Image Recognition*, arXiv:1512.03385). Every modern deep architecture uses them.
- **Gradient clipping** caps the gradient norm and prevents rare huge updates from destroying training.

## 4. Regularization

- **Weight decay** (L2-style penalty, decoupled in AdamW).
- **Dropout** randomly zeroes activations during training (Srivastava et al., JMLR, 2014).
- **Data augmentation:** crops, flips, colour jitter, Mixup (arXiv:1710.09412), CutMix, and for text, back-translation or paraphrasing.
- **Label smoothing**, **early stopping** and **stochastic depth**.

## 5. Core architectures

- **Convolutional neural networks (CNNs)** share weights across spatial positions, building in translation equivariance. Milestones: LeNet, AlexNet, VGG, ResNet, EfficientNet (arXiv:1905.11946), ConvNeXt (arXiv:2201.03545).
- **Recurrent networks (RNNs, LSTMs, GRUs)** process sequences step by step. The LSTM (Hochreiter and Schmidhuber, Neural Computation, 1997) solved the vanishing-gradient problem for long sequences. Transformers have largely replaced them, but their ideas return in state-space models.
- **Attention and transformers** (Vaswani et al., *Attention Is All You Need*, arXiv:1706.03762) replaced recurrence with self-attention and now dominate language, vision, audio and multimodal work. Part V covers them in depth.
- **Graph neural networks** pass messages between connected nodes, used for molecules, social networks and recommendation (Kipf and Welling, arXiv:1609.02907; Gilmer et al., arXiv:1704.01212).
- **State-space models** such as S4 (arXiv:2111.00396) and Mamba (Gu and Dao, arXiv:2312.00752) process long sequences in linear time and appear in hybrid architectures alongside attention.
- **Autoencoders** compress and reconstruct inputs; they lead into the generative models of Part VIII.

## 6. Training practice: a debugging checklist

Most deep learning work is debugging. Andrej Karpathy’s widely cited advice, *A Recipe for Training Neural Networks* (2019 blog post), remains a good guide. In order:

1. **Look at the data.** Inspect dozens of examples and their labels before writing a model.
2. **Get a baseline.** A trivial model and a simple known-good architecture.
3. **Overfit one batch.** If the model cannot drive loss near zero on 10 examples, there is a bug.
4. **Check the loss at initialization.** For k balanced classes it should be close to ln k.
5. **Tune the learning rate first.** It is the most important hyperparameter; sweep on a log scale.
6. **Watch training and validation curves together.** A gap means overfitting; flat curves mean underfitting or a bug.
7. **Change one thing at a time** and log every run.

## 7. Transfer learning and representation learning

Pretraining on a large dataset and fine-tuning on a small one is the default way to build models. Self-supervised methods learn representations without labels: contrastive learning (SimCLR, arXiv:2002.05709; CLIP, arXiv:2103.00020), masked modelling (BERT, arXiv:1810.04805; MAE, arXiv:2111.06377) and self-distillation (DINO, arXiv:2104.14294; DINOv2, arXiv:2304.07193).

## 8. Why deep learning works: open theory

Theory lags practice. Useful lenses include the universal approximation theorem (wide enough networks can approximate any continuous function), the neural tangent kernel for very wide networks (Jacot et al., arXiv:1806.07572), implicit regularization of SGD, the lottery ticket hypothesis (Frankle and Carbin, arXiv:1803.03635) and empirical scaling laws (Part V). A healthy specialist knows which claims are proven and which are folklore.

## Summary

- Backpropagation plus good initialization, normalization, residual connections and AdamW make deep networks trainable.
- CNNs encode spatial structure, RNNs and SSMs encode sequence order, transformers learn relations through attention, and GNNs handle graphs.
- Debug systematically: data first, overfit a batch, tune the learning rate, change one thing at a time.

## Further reading

- Goodfellow, Bengio and Courville, *Deep Learning* (MIT Press, 2016; free online).
- Prince, *Understanding Deep Learning* (MIT Press, 2023; free online). Excellent modern treatment.
- Bishop and Bishop, *Deep Learning: Foundations and Concepts* (Springer, 2024).
- Zhang, Lipton, Li and Smola, *Dive into Deep Learning* (Cambridge University Press, 2023; free online, runnable code).
- Stanford CS231n and fast.ai *Practical Deep Learning for Coders* (free online).
