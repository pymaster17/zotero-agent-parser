![](mineru-vlm_images/75ddb1df907a1a59d83e4e3f4dda780db81037defa7b52a750069e0a23ce2a78.jpg)  
Figure 1: Framework of proposed model. ‘Pitch Cont.’ is short for the normalized pitch contour. Rhythm block with holes represents not all the rhythm information. Signals are represented as blocks to denote their information components.

## 2. Proposed Approach

We aim to perform one-shot VC effectively by SRD. In this section, we first describe our system architecture. Then we introduce the adversarial mutual information learning and show how one-shot VC on different speech representation is achieved.

## 2.1. Architecture of the proposed system

As shown in Fig.1, the architecture of the proposed model is composed of six modules: rhythm encoder, pitch encoder, content encoder, timbre encoder, pitch decoder and speech decoder.

Speech representation encoders: Inspired by SpeechSplit [25], the rhythm encoder $E_{r}$ , pitch encoder $E_{p}$ , content encoder $E_{c}$ have the same structure, which consists of a stack of $5 \times 1$ convolutional layers and a stack of bidirectional long short-term memory (BiLSTM) layers. Besides mel-spectrogram, the pitch contour also carries information of rhythm [15]. Before the input mel-spectrogram S and normalized pitch contour P are fed to the content encoder and pitch encoder, random resampling [23] operation along the time dimension is performed to remove rhythm information. The model only relies on the rhythm encoder to recover the rhythm information. The speaker encoder $[5]$ $E_{t}$ is used to provide global speech characteristics to control the speaker identity. Denote the random resampling operation as $RR(\cdot)$ , then we have:

$$
\begin{array}{l l} \mathbf {Z} _ {r} = E _ {r} (\mathbf {S}), & \mathbf {Z} _ {c} = E _ {c} (R R (\mathbf {S})), \\ \mathbf {Z} _ {t} = E _ {t} (\mathbf {S}), & \mathbf {Z} _ {p} = E _ {p} (R R (\mathbf {P})) \end{array}\tag{1}
$$

Decoders: The speech decoder $D_{s}$ takes the output of all encoders as its input, and outputs speech spectrogram $\hat{S}$ . The input to the pitch decoder $D_{p}$ is $Z_{p}$ and $Z_{r}$ . The output of $D_{p}$ is generated normalized pitch contour $\hat{P}$ . As for implementation details, Fig.2 shows the network architecture used in our experiments.

$$
\hat {\pmb {S}} = D _ {s} (\pmb {Z} _ {r}, \pmb {Z} _ {p}, \pmb {Z} _ {c}, \pmb {Z} _ {t}), \quad \hat {\pmb {P}} = D _ {p} (\pmb {Z} _ {r}, \pmb {Z} _ {p})\tag{2}
$$

During training, the output of $D_{s}$ tries to reconstruct the input spectrogram $S$ , the output of $D_{p}$ tries to reconstruct the input normalized pitch contour P. Decoders are jointly trained with encoders by minimizing the reconstruction losses:

![](mineru-vlm_images/4f2d20021330c6190cd2a1bb069783d61c40377ee56a639de4cf7afa7fe9d0c0.jpg)  
Figure 2: The architecture of proposed model.

$$
\mathcal {L} _ {\text { s - recon }} = \mathbb {E} \left[ \| \hat {\boldsymbol {S}} - \boldsymbol {S} \| _ {1} ^ {2} + \| \hat {\boldsymbol {S}} - \boldsymbol {S} \| _ {2} ^ {2} \right]\tag{3}
$$

$$
\mathcal {L} _ {\mathrm{p-recon}} = \mathbb {E} \left[ \| \hat {\boldsymbol {P}} - \boldsymbol {P} \| _ {2} ^ {2} \right]\tag{4}
$$

## 2.2. Adversarial mutual information learning

As shown in Fig.1, we use common classifier $C_{1}$ and adversarial speaker classifier $C_{2}$ to recognize the identity of speaker. The vCLUB [24] is used to compute the upper bound of MI for irrelevant information of the speaker. A measure of the dependence between two different variables can be formulated as:

$$
\mathcal {I} (X, Y) = \int_ {X} \int_ {Y} P (X, Y) \log {\frac {P (X , Y)}{P (X) P (Y)}}\tag{5}
$$

where $P(X)$ and $P(Y)$ are the marginal distributions of $X$ and $Y$ respectively, and $P(X,Y)$ denotes the joint distribution of $X$ and $Y$ .

Gradient Reverse: Assumed the speaker information u is related to timbre $Z_{t}$ only, while independent of rhyme $Z_{r}$ , pitch $Z_{p}$ and content $Z_{c}$ . First, we aim to disentangle speaker-irrelevant information $\{Z_{r}, Z_{p}, Z_{c}\}$ from speaker relevant timber $Z_{t}$ . Instead of directly minimizing $\mathcal{I}(\{Z_{r}, Z_{p}, Z_{c}\}, Z_{t})$ , we can maximize $\mathcal{I}(Z_{t}, u)$ and minimize $\mathcal{I}(\{Z_{r}, Z_{p}, Z_{c}\}, u)$ respectively, which can be implemented as common classifier $C_{1}$ and adversarial speaker classifier $C_{2}$ . As shown in Fig.2, the input of $C_{1}$ is $Z_{t}$ and the input of $C_{2}$ is $\{Z_{r}, Z_{p}, Z_{c}\}$ . GRL [26] is inserted in $C_{2}$ as the adversarial classifier. The two classifiers can be formulated as:

$$
\begin{array}{l} \mathcal {L} _ {\text {com - cls}} \left(\boldsymbol {\theta} _ {e _ {c _ {1}}}, \boldsymbol {\theta} _ {c _ {1}}\right) = - \sum_ {k = 1} ^ {K} \mathbb {I} (u = = k) \log p _ {k} ^ {\prime} \\ \mathcal {L} _ {\text {adv - cls}} \left(\boldsymbol {\theta} _ {e _ {c _ {2}}}, \boldsymbol {\theta} _ {c _ {2}}\right) = - \sum_ {k = 1} ^ {K} \mathbb {I} (u = = k) \log p _ {k} \end{array}\tag{6}
$$

where $\mathbb{I}(\cdot)$ is the indicator function, $K$ is the number of speakers and $u$ denotes speaker who produced speech $x$ , $p_k$ is the probability of speaker $k$ , $\theta_{e_{c_1}}$ denotes the parameters of $E_t$ , and $\theta_{e_{c_2}}$ denotes the parameters of $\{E_r, E_p, E_c\}$ . $\theta_{c_1}$ and $\theta_{c_2}$ denote the parameters of $C_1$ and $C_2$ respectively.

Mutual information: A vCLUB of mutual information is defined by:

$$
\begin{array}{r l} & {\mathcal {I} (\boldsymbol {X}, \boldsymbol {Y}) = \mathbb {E} _ {p (\boldsymbol {X}, \boldsymbol {Y})} [ \log q _ {\theta} (\boldsymbol {Y} \mid \boldsymbol {X}) ]} \\ & {\qquad - \mathbb {E} _ {p (\boldsymbol {X})} \mathbb {E} _ {p (\boldsymbol {Y})} [ \log q _ {\theta} (\boldsymbol {Y} \mid \boldsymbol {X}) ]} \end{array}\tag{7}
$$

where $X, Y \in \{Z_{r}, Z_{p}, Z_{c}\}$ , $q_{\theta}(Y|X)$ is a variational distribution with parameter $\theta$ to approximate $p(Y|X)$ . The unbiased