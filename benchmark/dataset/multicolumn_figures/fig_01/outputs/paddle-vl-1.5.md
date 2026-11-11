![](paddle-vl-1.5_images/img_in_image_box_153_152_535_513.jpg)


Figure 1: Framework of proposed model. 'Pitch Cont.' is short for the normalized pitch contour. Rhythm block with holes represents not all the rhythm information. Signals are represented as blocks to denote their information components.


### 2. Proposed Approach

We aim to perform one-shot VC effectively by SRD. In this section, we first describe our system architecture. Then we introduce the adversarial mutual information learning and show how one-shot VC on different speech representation is achieved.

#### 2.1. Architecture of the proposed system

As shown in Fig.1, the architecture of the proposed model is composed of six modules: rhythm encoder, pitch encoder, content encoder, timbre encoder, pitch decoder and speech decoder.

Speech representation encoders: Inspired by SpeechSplit [25], the rhythm encoder  $E_r$, pitch encoder  $E_p$, content encoder  $E_c$ have the same structure, which consists of a stack of  $5 \times 1$ convolutional layers and a stack of bidirectional long short-term memory (BiLSTM) layers. Besides mel-spectrogram, the pitch contour also carries information of rhythm [15]. Before the input mel-spectrogram S and normalized pitch contour P are fed to the content encoder and pitch encoder, random resampling [23] operation along the time dimension is performed to remove rhythm information. The model only relies on the rhythm encoder to recover the rhythm information. The speaker encoder [5]  $E_t$ is used to provide global speech characteristics to control the speaker identity. Denote the random resampling operation as  $RR(\cdot)$, then we have:

$$
\begin{aligned}\mathbf{Z}_{r}&=E_{r}(\mathbf{S}),\quad\mathbf{Z}_{c}=E_{c}(R R(\mathbf{S})),\\\mathbf{Z}_{t}&=E_{t}(\mathbf{S}),\quad\mathbf{Z}_{p}=E_{p}(R R(\mathbf{P}))\end{aligned}
$$

Decoders: The speech decoder $D_s$takes the output of all encoders as its input, and outputs speech spectrogram$\hat{S}$. The input to the pitch decoder $D_p$is$Z_p$and$Z_r$. The output of $D_p$is generated normalized pitch contour$\hat{P}$. As for implementation details, Fig.2 shows the network architecture used in our experiments.

$$
\hat{\boldsymbol{S}}=\boldsymbol{D}_{s}\left(\mathbf{Z}_{r},\mathbf{Z}_{p},\mathbf{Z}_{c},\mathbf{Z}_{t}\right),\quad\hat{\boldsymbol{P}}=\boldsymbol{D}_{p}\left(\mathbf{Z}_{r},\mathbf{Z}_{p}\right)
$$

During training, the output of  $D_{s}$ tries to reconstruct the input spectrogram S, the output of  $D_{p}$ tries to reconstruct the

![](paddle-vl-1.5_images/img_in_image_box_626_151_1078_331.jpg)


Figure 2: The architecture of proposed model.


input normalized pitch contour P. Decoders are jointly trained with encoders by minimizing the reconstruction losses:

$$
\mathcal{L}_{\mathrm{s-r e c o n}}=\mathbb{E}\left[\|\hat{\boldsymbol{S}}-\boldsymbol{S}\|_{1}^{2}+\|\hat{\boldsymbol{S}}-\boldsymbol{S}\|_{2}^{2}\right]
$$

$$
\mathcal{L}_{\mathrm{p-r e c o n}}=\mathbb{E}\left[\|\hat{\boldsymbol{P}}-\boldsymbol{P}\|_{2}^{2}\right]
$$

#### 2.2. Adversarial mutual information learning

As shown in Fig.1, we use common classifier  $C_{1}$ and adversarial speaker classifier  $C_{2}$ to recognize the identity of speaker. The vCLUB [24] is used to compute the upper bound of MI for irrelevant information of the speaker. A measure of the dependence between two different variables can be formulated as:

$$
\mathcal{I}(X,Y)=\int_{X}\int_{Y}P(X,Y)\log\frac{P(X,Y)}{P(X)P(Y)}
$$

where  $P(X)$ and  $P(Y)$ are the marginal distributions of X and Y respectively, and  $P(X,Y)$ denotes the joint distribution of X and Y.

Gradient Reverse: Assumed the speaker information $u$is related to timbre$\mathbf{Z}_t$only, while independent of rhyme$\mathbf{Z}_r$, pitch $\mathbf{Z}_p$and content$\mathbf{Z}_c$. First, we aim to disentangle speaker-irrelevant information $\{\mathbf{Z}_r, \mathbf{Z}_p, \mathbf{Z}_c\}$from speaker relevant timber$\mathbf{Z}_t$. Instead of directly minimizing $\mathcal{I}(\{\mathbf{Z}_r, \mathbf{Z}_p, \mathbf{Z}_c\}, \mathbf{Z}_t)$, we can maximize $\mathcal{I}(\mathbf{Z}_t, u)$and minimize$\mathcal{I}(\{\mathbf{Z}_r, \mathbf{Z}_p, \mathbf{Z}_c\}, u)$respectively, which can be implemented as common classifier$C_1$and adversarial speaker classifier$C_2$. As shown in Fig.2, the input of $C_1$is$\mathbf{Z}_t$and the input of$C_2$is$\{\mathbf{Z}_r, \mathbf{Z}_p, \mathbf{Z}_c\}$. GRL [26] is inserted in $C_2$ as the adversarial classifier. The two classifiers can be formulated as:

$$
\begin{aligned}\mathcal{L}_{com-cls}\left(\boldsymbol{\theta}_{e_{c_{1}}},\boldsymbol{\theta}_{c_{1}}\right)&=-\sum_{k=1}^{K}\mathbb{I}(u==k)\log p_{k}^{\prime}\\\mathcal{L}_{adv-cls}\left(\boldsymbol{\theta}_{e_{c_{2}}},\boldsymbol{\theta}_{c_{2}}\right)&=-\sum_{k=1}^{K}\mathbb{I}(u==k)\log p_{k}\end{aligned}
$$

where  $\mathbb{I}(\cdot)$ is the indicator function,  $K$ is the number of speakers and  $u$ denotes speaker who produced speech  $x$,  $p_k$ is the probability of speaker  $k$,  $\theta_{e_{c_1}}$ denotes the parameters of  $E_t$, and  $\theta_{e_{c_2}}$ denotes the parameters of  $\{E_r, E_p, E_c\}$.  $\theta_{c_1}$ and  $\theta_{c_2}$ denote the parameters of  $C_1$ and  $C_2$ respectively.

Mutual information: A vCLUB of mutual information is defined by:

$$
\begin{aligned}\mathcal{I}(\boldsymbol{X},\boldsymbol{Y})=&\mathbb{E}_{p(\boldsymbol{X},\boldsymbol{Y})}\left[\log q_{\theta}(\boldsymbol{Y}\mid\boldsymbol{X})\right]\\&-\mathbb{E}_{p(\boldsymbol{X})}\mathbb{E}_{p(\boldsymbol{Y})}\left[\log q_{\theta}(\boldsymbol{Y}\mid\boldsymbol{X})\right]\end{aligned}
$$

where  $X, Y \in \{Z_r, Z_p, Z_c\}$,  $q_\theta(Y|X)$ is a variational distribution with parameter  $\theta$ to approximate  $p(Y|X)$. The unbiased
