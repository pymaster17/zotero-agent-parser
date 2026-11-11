![](paddle-structure-v3_images/img_in_chart_box_109_131_578_347.jpg)


Figure 3. Relationship between the variance of input distributions and the spike firing frequencies. 


inputs. However, the input distributions vary across different neurons. A key issue with previous spike encoding is its failure to perceive the variance of input distributions,resulting in difficulties to maintain a reasonable firing rate.Distribution-aware frequency encoding. We introduce a distribution-aware frequency encoding, which adjusts the input distribution for each neural layer. We achieve stable and manually controllable spike firing frequencies by elasticating membrane potentials with a scaling factor $\pmb{\alpha}(t)$, and the elastic membrane potential is$\hat{\pmb m}(t)={\pmb m}(t)/{\pmb\alpha}(t)$ .As illustrated in Fig. 3, by adjusting the variance of the input distribution, we can encode spikes in different frequencies,where a larger variance distribution results in a higher spike firing rate. We define the scaling factor as k times the mean of membrane potential amplitude,$\textstyle\frac{1}{n}\sum_{i=1}^{n}|\pmb{m}_{i}(t)|$ :

$$
\mathbf{\alpha}^{l}(t)\overset{\operatorname{d e f}}{=}\frac{k}{n}\sum_{i=1}^{n}\left|\mathbf{\mathit{m}}_{i}^{l,(1)}(t)\right|,
$$

where $\boldsymbol{m}_{i}^{l,(1)}(t)$indicates the membrane potential under the first batch of training data. For stable training, we determine every$\boldsymbol{\alpha}^{l}(t)$by the first batch, and then freeze$\boldsymbol{\alpha}^{l}(t)$in training. We replace the$\pmb{m}^{l}(t)$in$\mathrm{E q.8}$with the elastic membrane potential$\hat{\pmb{m}}^{l}(t)$ and obtain the frequency encoding:

$$
\mathbf{\mathit{s}}^{\pm}(t)=\begin{cases}{-1,\quad\operatorname{i f}\mathbf{\mathit{m}}(t)<-\mathbf{\alpha}(t)}\\ {0,\quad\operatorname{i f}\mathbf{\mathit{m}}(t)\in(-\mathbf{\alpha}(t),+\mathbf{\alpha}(t))}\\ {+1,\quad\operatorname{i f}\mathbf{\mathit{m}}(t)>+\mathbf{\alpha}(t)}\\ \end{cases}.
$$

In Eq.10, we define k as an adjustable hyperparameter.When reducing k, it equally reduces the spike threshold in Eq.11, leading to an increased spike frequency; conversely,increasing k reduces the spike frequency.

Then, we will understand $\boldsymbol{\alpha}^{l}(t)$ |from the perspective of the variance of input, which distribution is widely believed as roughly zero-mean Gaussian or Laplacian (Lin et al.,2022; Banner et al., 2019). For simplification, we also use this assumption; for more complex distributions, it can be proved similarly as follows.



Lemma 1. Given a zero-mean Gaussion or Laplacian membrane potential m,$i.e.,m\:\sim\:\mathcal{N}(0,\sigma^{2}){~o r~}m\:\sim\:L a(0,b)$the scaling factor$\begin{array}{r}{\boldsymbol{\alpha}^{l}(t)\;\dot{\boldsymbol{\imath}}s\;\sqrt{\frac{2}{\pi}}\sigma k\;o r\;b k}\end{array}$ 



This is proved by calculating the expectation of $\alpha^{l}(t)$,and$\begin{array}{r}{\mathbf{\alpha}^{l}(t)\stackrel{\mathrm{~\tiny~\hat{~}~}}{=}k\mathbb{E}[|\mathbf{m}^{\dot{l}}(t)|]=k\int_{-\infty}^{\infty}|m|\hat{f}(m)}\end{array}$dm, where$f(.)$ is zero-mean Gaussian or Laplacian distribution. As Lemma 1,$\boldsymbol{\alpha}^{l}(t)$ is linearly related to the standard deviation σ.

#### 4.3. Spike Amplitude Encoding 

Eq.2 also neglects the intensity of membrane potential intensity. To preserve the intensity information, we encode the expectation of membrane potentials into spikes amplitude. This is achieved by scaling spike amplitude to $\mathbf{\alpha}^{l}\mathbf{\hat{(}}t\mathbf{)}$ which formulates an identity transformation for membrane potentials in expectation:

$$
\mathbf{\mathit{s}}^{\pm}(t)=\begin{cases}{-\mathbf{\alpha}(t),}&{\:\operatorname{i f}\mathbf{\mathit{m}}(t)<-\mathbf{\alpha}(t)}\\ {0,}&{\:\operatorname{i f}\mathbf{\mathit{m}}(t)\in(-\mathbf{\alpha}(t),+\mathbf{\alpha}(t))}\\ {+\mathbf{\alpha}(t),}&{\:\operatorname{i f}\mathbf{\mathit{m}}(t)>+\mathbf{\alpha}(t)}\\ \end{cases}. .  (12)
$$

In this case, the backpropagation is the same as $\mathrm{E q.7}$,since Eq.12 is equivalent to dividing and then multiplying Eq.8 by$\pmb{\alpha}(t)$before and after respectively. Due to the spike amplitude becoming$\boldsymbol{\alpha}^{l}(t)$ , we accordingly revise the membrane potential update formula Eq.3 as:

$$
\mathbf{\mathit{v}}^{l}(t)=\mathbf{\mathit{m}}^{l}(t)(\mathbf{\alpha}(t)-\mathbf{\mathit{s}}^{l}(t))+v_{r e s e t}\mathbf{\mathit{s}}^{l}(t).
$$

Notably, at each time step t, we employ a layerwise amplitude encoding. Due to the commutative property of multiplication, we can first conduct matrix multiplications with unit amplitude spikes, and then reweight the results using spike amplitude. After training, the spike amplitude can merge with the weights in this layer. Amplitude encoding does not change the addition property of spike-driven operations.

#### 4.4. Conquering Language Modeling with SNNs 

We refer to the proposed spike encoding in Eq.1,12,13 as elastic bi-spiking mechanisms, which jointly encodes ex tended direction, frequency, and amplitude information of membrane potentials. We replace the traditional LIF neurons with elastic bi-spiking mechanisms and construct directly trainable language-oriented SNNs, termed SpikeLM.We theoretically prove that elastic bi-spiking mechanisms ensure high optimization stability in SpikeLM, guaranteeing its performance in general language tasks. This is achieved by dynamical isometry: if a neural network achieves dynamical isometry, it prevents gradients from vanishing or exploding, maintaining nearly all values of its input-output Jacobian matrixes around one. A neural network can generally be viewed as a series of blocks $f_{\pmb{\theta}^{j}}^{j}$ with parameters 

$\boldsymbol{\theta}^{j}$ 



$$
f(x_{0})=f_{\mathbf{\theta}^{L}}^{L}\circ f_{\mathbf{\theta}^{L-1}}^{L-1}\circ\cdots\circ f_{\mathbf{\theta}^{1}}^{1}(x_{0}),
$$
