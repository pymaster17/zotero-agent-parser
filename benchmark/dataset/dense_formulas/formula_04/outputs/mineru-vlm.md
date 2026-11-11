![](mineru-vlm_images/14c981642f569d6e323999d879731be02a2a367cc4412adca9cd36a5a7d518ef.jpg)  
Figure 3. Relationship between the variance of input distributions and the spike firing frequencies.

inputs. However, the input distributions vary across different neurons. A key issue with previous spike encoding is its failure to perceive the variance of input distributions, resulting in difficulties to maintain a reasonable firing rate.

Distribution-aware frequency encoding. We introduce a distribution-aware frequency encoding, which adjusts the input distribution for each neural layer. We achieve stable and manually controllable spike firing frequencies by elastinating membrane potentials with a scaling factor $\boldsymbol{\alpha}(t)$ , and the elastic membrane potential is $\hat{\boldsymbol{m}}(t) = \boldsymbol{m}(t)/\boldsymbol{\alpha}(t)$ . As illustrated in Fig. 3, by adjusting the variance of the input distribution, we can encode spikes in different frequencies, where a larger variance distribution results in a higher spike firing rate. We define the scaling factor as k times the mean of membrane potential amplitude, $\frac{1}{n} \sum_{i=1}^{n} |\boldsymbol{m}_{i}(t)|$ :

$$
\boldsymbol {\alpha} ^ {l} (t) \stackrel {{\mathrm{def}}} {{=}} \frac {k}{n} \sum_ {i = 1} ^ {n} \left| \boldsymbol {m} _ {i} ^ {l, (1)} (t) \right|,\tag{10}
$$

where $\boldsymbol{m}_{i}^{l,(1)}(t)$ indicates the membrane potential under the first batch of training data. For stable training, we determine every $\boldsymbol{\alpha}^{l}(t)$ by the first batch, and then freeze $\boldsymbol{\alpha}^{l}(t)$ in training. We replace the $\boldsymbol{m}^{l}(t)$ in Eq.8 with the elastic membrane potential $\hat{\boldsymbol{m}}^{l}(t)$ and obtain the frequency encoding:

$$
\boldsymbol {s} ^ {\pm} (t) = \left\{ \begin{array}{l l} - 1, & \text {if} \boldsymbol {m} (t) <   - \boldsymbol {\alpha} (t) \\ 0, & \text {if} \boldsymbol {m} (t) \in (- \boldsymbol {\alpha} (t), + \boldsymbol {\alpha} (t)) \\ + 1, & \text {if} \boldsymbol {m} (t) > + \boldsymbol {\alpha} (t) \end{array} \right..\tag{11}
$$

In Eq.10, we define k as an adjustable hyperparameter. When reducing k, it equally reduces the spike threshold in Eq.11, leading to an increased spike frequency; conversely, increasing k reduces the spike frequency.

Then, we will understand $\boldsymbol{\alpha}^{l}(t)$ from the perspective of the variance of input, which distribution is widely believed as roughly zero-mean Gaussian or Laplacian (Lin et al., 2022; Banner et al., 2019). For simplification, we also use this assumption; for more complex distributions, it can be proved similarly as follows.

Lemma 1. Given a zero-mean Gaussian or Laplacian membrane potential $m$ , i.e., $m \sim \mathcal{N}(0, \sigma^2)$ or $m \sim La(0, b)$ , the scaling factor $\alpha^l(t)$ is $\sqrt{\frac{2}{\pi}} \sigma k$ or $bk$ .

This is proved by calculating the expectation of $\alpha^{l}(t)$ , and $\boldsymbol{\alpha}^{l}(t)=k\mathbb{E}[|\boldsymbol{m}^{l}(t)|]=k\int_{-\infty}^{\infty}|m|f(m)dm$ , where $f(.)$ is zero-mean Gaussian or Laplacian distribution. As Lemma 1, $\boldsymbol{\alpha}^{l}(t)$ is linearly related to the standard deviation $\sigma$ .

## 4.3. Spike Amplitude Encoding

Eq.2 also neglects the intensity of membrane potential intensity. To preserve the intensity information, we encode the expectation of membrane potentials into spikes amplitude. This is achieved by scaling spike amplitude to $\alpha^{l}(t)$ , which formulates an identity transformation for membrane potentials in expectation:

$$
\boldsymbol {s} ^ {\pm} (t) = \left\{ \begin{array}{l l} - \boldsymbol {\alpha} (t), & \text { if } \boldsymbol {m} (t) <   - \boldsymbol {\alpha} (t) \\ 0, & \text { if } \boldsymbol {m} (t) \in (- \boldsymbol {\alpha} (t), + \boldsymbol {\alpha} (t)) \\ + \boldsymbol {\alpha} (t), & \text { if } \boldsymbol {m} (t) > + \boldsymbol {\alpha} (t) \end{array} \right..\tag{12}
$$

In this case, the backpropagation is the same as Eq.7, since Eq.12 is equivalent to dividing and then multiplying Eq.8 by $\alpha(t)$ before and after respectively. Due to the spike amplitude becoming $\alpha^{l}(t)$ , we accordingly revise the membrane potential update formula Eq.3 as:

$$
\boldsymbol {v} ^ {l} (t) = \boldsymbol {m} ^ {l} (t) (\boldsymbol {\alpha} (t) - \boldsymbol {s} ^ {l} (t)) + v _ {r e s e t} \boldsymbol {s} ^ {l} (t).\tag{13}
$$

Notably, at each time step t, we employ a layerwise amplitude encoding. Due to the commutative property of multiplication, we can first conduct matrix multiplications with unit amplitude spikes, and then reweight the results using spike amplitude. After training, the spike amplitude can merge with the weights in this layer. Amplitude encoding does not change the addition property of spike-driven operations.

## 4.4. Conquering Language Modeling with SNNs

We refer to the proposed spike encoding in Eq.1,12,13 as elastic bi-spiking mechanisms, which jointly encodes extended direction, frequency, and amplitude information of membrane potentials. We replace the traditional LIF neurons with elastic bi-spiking mechanisms and construct directly trainable language-oriented SNNs, termed SpikeLM.

We theoretically prove that elastic bi-spiking mechanisms ensure high optimization stability in SpikeLM, guaranteeing its performance in general language tasks. This is achieved by dynamical isometry: if a neural network achieves dynamical isometry, it prevents gradients from vanishing or exploding, maintaining nearly all values of its input-output Jacobian matrixes around one. A neural network can generally be viewed as a series of blocks $f_{\theta^{j}}^{j}$ with parameters $\theta^{j}$ :

$$
f (x _ {0}) = f _ {\boldsymbol {\theta} ^ {L}} ^ {L} \circ f _ {\boldsymbol {\theta} ^ {L - 1}} ^ {L - 1} \circ \dots \circ f _ {\boldsymbol {\theta} ^ {1}} ^ {1} (x _ {0}),\tag{14}
$$