![](mineru-pipeline_images/5bfcedf2c3562e7e98657d6dde4fe0c4d10755b0be7e9fd3442c4b7aee926bf3.jpg)  
Figure 3. Relationship between the variance of input distributions and the spike firing frequencies.

inputs. However, the input distributions vary across different neurons. A key issue with previous spike encoding is its failure to perceive the variance of input distributions, resulting in difficulties to maintain a reasonable firing rate.

Distribution-aware frequency encoding. We introduce a distribution-aware frequency encoding, which adjusts the input distribution for each neural layer. We achieve stable and manually controllable spike firing frequencies by elasticating membrane potentials with a scaling factor ${ \pmb { \alpha } } ( t )$ , and the elastic membrane potential is $\hat { m } ( t ) = m ( t ) / \alpha ( t )$ . As illustrated in Fig. 3, by adjusting the variance of the input distribution, we can encode spikes in different frequencies, where a larger variance distribution results in a higher spike firing rate. We define the scaling factor as k times the mean of membrane potential amplitude, $\begin{array} { r } { \frac { 1 } { n } \sum _ { i = 1 } ^ { n } | m _ { i } ( t ) } \end{array}$

$$
\pmb { \alpha } ^ { l } ( t ) \ { \stackrel { \mathrm { d e f } } { = } } \ { \frac { k } { n } } \sum _ { i = 1 } ^ { n } \left| \pmb { m } _ { i } ^ { l , ( 1 ) } ( t ) \right| ,\tag{10}
$$

where $m _ { i } ^ { l , ( 1 ) } ( t )$ indicates the membrane potential under the first batch of training data. For stable training, we determine every $\alpha ^ { l } ( t )$ by the first batch, and then freeze $\pmb { \alpha } ^ { l } ( t )$ in training. We replace the $m ^ { l } ( t )$ in Eq.8 with the elastic membrane potential $\hat { m } ^ { l } ( t )$ and obtain the frequency encoding:

$$
s ^ { \pm } ( t ) = \left\{ \begin{array} { l l } { - 1 , } & { \mathrm { i f } m ( t ) < - \alpha ( t ) } \\ { 0 , } & { \mathrm { i f } m ( t ) \in ( - \alpha ( t ) , + \alpha ( t ) ) \ : . } \\ { + 1 , } & { \mathrm { i f } m ( t ) > + \alpha ( t ) } \end{array} \right.\tag{11}
$$

In Eq.10, we define k as an adjustable hyperparameter. When reducing k, it equally reduces the spike threshold in Eq.11, leading to an increased spike frequency; conversely, increasing k reduces the spike frequency.

Then, we will understand $\pmb { \alpha } ^ { l } ( t )$ from the perspective of the variance of input, which distribution is widely believed as roughly zero-mean Gaussian or Laplacian (Lin et al., 2022; Banner et al., 2019). For simplification, we also use this assumption; for more complex distributions, it can be proved similarly as follows.

Lemma 1. Given a zero-mean Gaussion or Laplacian membrane potential m, $i . e . , m \sim \mathcal { N } ( 0 , \sigma ^ { 2 } )$ or $m \sim L a ( 0 , b )$ the scaling factor $\pmb { \alpha } ^ { l } ( t )$ is $\textstyle { \sqrt { \frac { 2 } { \pi } } }$ σk or bk.

This is proved by calculating the expectation of $\alpha ^ { l } ( t )$ , and $\begin{array} { r } { \pmb { \alpha } ^ { l } ( t ) = k \mathbb { E } [ | \pmb { m } ^ { l } ( t ) | ] = k \int _ { - \infty } ^ { \bar { \infty } } | \pmb { m } | \bar { f } ( \pmb { m } ) } \end{array}$ dm, where $f ( . )$ is zero-mean Gaussian or Laplacian distribution. As Lemma 1, $\alpha ^ { l } ( t )$ is linearly related to the standard deviation σ.

## 4.3. Spike Amplitude Encoding

Eq.2 also neglects the intensity of membrane potential intensity. To preserve the intensity information, we encode the expectation of membrane potentials into spikes amplitude. This is achieved by scaling spike amplitude to $\alpha ^ { l } ( t )$ which formulates an identity transformation for membrane potentials in expectation:

$$
s ^ { \pm } ( t ) = \left\{ \begin{array} { l l } { - \alpha ( t ) , } & { \mathrm { i f } m ( t ) < - \alpha ( t ) } \\ { 0 , } & { \mathrm { i f } m ( t ) \in ( - \alpha ( t ) , + \alpha ( t ) ) \ : . } \\ { + \alpha ( t ) , } & { \mathrm { i f } m ( t ) > + \alpha ( t ) } \end{array} \right.\tag{12}
$$

In this case, the backpropagation is the same as Eq.7, since Eq.12 is equivalent to dividing and then multiplying Eq.8 by ${ \pmb { \alpha } } ( t )$ before and after respectively. Due to the spike amplitude becoming $\alpha ^ { l } ( t )$ , we accordingly revise the membrane potential update formula Eq.3 as:

$$
\pmb { v } ^ { l } ( t ) = \pmb { m } ^ { l } ( t ) ( \pmb { \alpha } ( t ) - \pmb { s } ^ { l } ( t ) ) + v _ { r e s e t } \pmb { s } ^ { l } ( t ) .\tag{13}
$$

Notably, at each time step t, we employ a layerwise amplitude encoding. Due to the commutative property of multiplication, we can first conduct matrix multiplications with unit amplitude spikes, and then reweight the results using spike amplitude. After training, the spike amplitude can merge with the weights in this layer. Amplitude encoding does not change the addition property of spike-driven operations.

## 4.4. Conquering Language Modeling with SNNs

We refer to the proposed spike encoding in Eq.1,12,13 as elastic bi-spiking mechanisms, which jointly encodes extended direction, frequency, and amplitude information of membrane potentials. We replace the traditional LIF neurons with elastic bi-spiking mechanisms and construct directly trainable language-oriented SNNs, termed SpikeLM.

We theoretically prove that elastic bi-spiking mechanisms ensure high optimization stability in SpikeLM, guaranteeing its performance in general language tasks. This is achieved by dynamical isometry: if a neural network achieves dynamical isometry, it prevents gradients from vanishing or exploding, maintaining nearly all values of its input-output Jacobian matrixes around one. A neural network can generally be viewed as a series of blocks $f _ { \theta ^ { j } } ^ { j }$ with parameters $\theta ^ { j } ;$

$$
f ( x _ { 0 } ) = f _ { \pmb { \theta } ^ { L } } ^ { L } \circ f _ { \pmb { \theta } ^ { L - 1 } } ^ { L - 1 } \circ \cdot \cdot \cdot \circ f _ { \pmb { \theta } ^ { 1 } } ^ { 1 } ( x _ { 0 } ) ,\tag{14}
$$