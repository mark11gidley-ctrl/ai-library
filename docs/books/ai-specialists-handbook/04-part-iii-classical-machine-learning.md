# Part III: Classical machine learning


Classical machine learning teaches the ideas every later method depends on: generalization, the bias–variance trade-off, regularization and honest evaluation. It is also still the best tool for most tabular business data, where gradient-boosted trees routinely beat deep networks (Grinsztajn et al., *Why do tree-based models still outperform deep learning on tabular data?*, arXiv:2207.08815).

## 1. The learning problem

Given examples (x\_i, y\_i) drawn from an unknown distribution, we want a function f that predicts y well on **new** data. We minimize the empirical risk on training data while controlling model complexity so the result generalizes:

$$
\hat{f} = \arg\min_{f \in \mathcal{F}} \; \frac{1}{n}\sum_{i=1}^{n} L\big(f(x_i), y_i\big) + \lambda\, \Omega(f)
$$


- **Supervised learning** has labels (regression for numbers, classification for categories).
- **Unsupervised learning** finds structure without labels (clustering, dimensionality reduction, density estimation).
- **Self-supervised learning** creates labels from the data itself, such as predicting the next word. It powers modern foundation models.
- **Semi-supervised and weakly supervised learning** combine a few labels with much unlabelled or noisily labelled data.

## 2. Generalization, bias and variance

- **Underfitting** (high bias): the model is too simple to capture the pattern. **Overfitting** (high variance): the model memorizes noise.
- **Regularization** limits complexity: L2 (ridge) shrinks weights, L1 (lasso) drives some to exactly zero, early stopping halts training before overfitting.
- **Cross-validation** (k-fold) estimates performance when data is scarce. Use nested cross-validation when you also tune hyperparameters.
- **Learning curves** (score against training-set size) tell you whether more data or a bigger model will help.
- **Double descent.** Very large models can generalize better after passing the point where they fit training data exactly (Belkin et al., arXiv:1812.11118; Nakkiran et al., arXiv:1912.02292). Classical intuition about capacity needs this update.

## 3. The core algorithms

| Algorithm | Type | Key idea | Strengths | Watch out for |
| --- | --- | --- | --- | --- |
| Linear regression | Regression | Least squares fit of a weighted sum | Fast, interpretable | Assumes linearity; outliers |
| Logistic regression | Classification | Sigmoid of a linear score, cross-entropy loss | Calibrated probabilities, strong baseline | Needs feature engineering for nonlinearity |
| k-nearest neighbours | Both | Vote of the closest training points | No training | Slow at scale; curse of dimensionality |
| Naive Bayes | Classification | Bayes’ rule with independent features | Very fast, good for text | Independence assumption |
| Decision trees | Both | Recursive splits that reduce impurity | Interpretable, handles mixed data | Overfit alone |
| Random forests | Both | Average of many decorrelated trees (bagging) | Robust default | Larger models, less interpretable |
| Gradient boosting (XGBoost, LightGBM, CatBoost) | Both | Trees added one at a time to fix residual errors | Best accuracy on tabular data | Needs tuning; can overfit |
| Support vector machines | Both | Maximum-margin boundary, kernel trick | Strong on small, high-dimensional data | Scales poorly past \~100k examples |
| k-means | Clustering | Assign to nearest centroid, update centroids | Simple, fast | Must choose k; assumes round clusters |
| Gaussian mixture models | Clustering, density | Mixture of Gaussians fit by EM | Soft assignments | Local optima |
| PCA | Dimensionality reduction | Project onto top variance directions via SVD | Fast, linear | Misses nonlinear structure |
| t-SNE, UMAP | Visualization | Preserve local neighbourhoods in 2-D | Good pictures of clusters | Distances between clusters are not meaningful |

**Worked example: logistic regression.** The model predicts p(y = 1 | x) = σ(w^T x + b), where σ(z) = 1 / (1 + e^\{−z\}). Its gradient has the elegant form below, which is the same “prediction minus target” structure you will see in neural network output layers:

$$
\nabla_w L = \frac{1}{n}\sum_{i=1}^{n} \big(\sigma(w^{\top}x_i + b) - y_i\big)\, x_i
$$


## 4. Feature engineering

- Scale numeric features (standardization) for distance-based and gradient-based models.
- Encode categories with one-hot, target or ordinal encoding; handle high cardinality carefully to avoid leakage.
- Create domain features (ratios, time since an event, rolling averages). On tabular problems this is often where most of the gain lies.
- Handle missing values explicitly; “missing” is often informative.

## 5. Evaluation for classical models

- **Regression:** mean absolute error, root mean squared error, R².
- **Classification:** accuracy, precision, recall, F1, ROC-AUC and PR-AUC (prefer PR-AUC when positives are rare), log loss, and calibration (reliability diagrams, expected calibration error).
- **Imbalanced data:** stratified splits, class weights, threshold tuning and the right metric matter more than resampling tricks.
- **Leakage** is the most common source of results that are too good to be true: features that encode the label, future information, or duplicates across splits.

## 6. Probabilistic and Bayesian methods

Bayesian linear regression, Gaussian processes (Rasmussen and Williams, *Gaussian Processes for Machine Learning*, MIT Press, 2006), hidden Markov models and probabilistic graphical models remain important wherever calibrated uncertainty, small data or structured reasoning matter. Bayesian optimization, built on Gaussian processes, is a standard way to tune expensive hyperparameters.

## Summary

- The central goal is generalization; every technique either fits the data better or controls overfitting.
- For tabular data, start with gradient-boosted trees and a logistic or linear baseline.
- Most failures come from leakage, the wrong metric or a test set that does not match deployment.

## Further reading

- James, Witten, Hastie, Tibshirani and Taylor, *An Introduction to Statistical Learning*, with Python edition (Springer, 2023; free online).
- Hastie, Tibshirani and Friedman, *The Elements of Statistical Learning*, 2nd ed. (Springer, 2009; free online).
- Bishop, *Pattern Recognition and Machine Learning* (Springer, 2006).
- Murphy, *Probabilistic Machine Learning: An Introduction* (MIT Press, 2022) and *Advanced Topics* (2023), both free online.
- Chen and Guestrin, *XGBoost: A Scalable Tree Boosting System* (arXiv:1603.02754).
- The scikit-learn user guide.
