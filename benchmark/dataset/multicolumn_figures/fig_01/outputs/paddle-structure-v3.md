![](paddle-structure-v3_images/img_in_image_box_147_146_536_515.jpg)


Figure 1: Framework of proposed model.'Pitch Cont.' is short for the normalized pitch contour. Rhythm block with holes represents not all the rhythm information. Signals are represented as blocks to denote their information components.


### 2. Proposed Approach 

We aim to perform one-shot VC effectively by SRD. In this section, we first describe our system architecture. Then we introduce the adversarial mutual information learning and show how one-shot VC on different speech representation is achieved.

#### 2.1. Architecture of the proposed system 

As shown in Fig.1, the architecture of the proposed model is composed of six modules:rhythm encoder,pitch encoder, content encoder, timbre encoder, pitch decoder and speech decoder.

Speech representation encoders: Inspired by SpeechSplit [25], the rhythm encoder $E_{r}$, pitch encoder$E_{p}$, content encoder$E_{c}$have the same structure, which consists of a stack of$5\times1$convolutional layers and a stack of bidirectional long short-term memory (BiLSTM) layers. Besides mel-spectrogram, the pitch contour also carries information of rhythm [15]. Before the in put mel-spectrogram S and normalized pitch contour$P$ are fed tothe content encoder andpitch encoder,random resampling [23] operation along the time dimension is performed to remove rhythm information. The model only relies on the rhythm encoder to recover the rhythm information. The speaker encoder [5]$E_{t}$is used to provide global speech characteristics to control the speaker identity. Denote the random resampling operation as$R R(\cdot)$ ), then we have:

$$
\begin{aligned}\boldsymbol{Z}_{r}=E_{r}(\boldsymbol{S}),\quad\boldsymbol{Z}_{c}=E_{c}(R R(\boldsymbol{S})),\\\boldsymbol{Z}_{t}=E_{t}(\boldsymbol{S}),\quad\boldsymbol{Z}_{p}=E_{p}(R R(\boldsymbol{P}))\end{aligned}
$$

Decoders: The speech decoder $D_{s}$takes the output of all encoders as its input, and outputs speech spectrogram$\hat{\boldsymbol{S}}$. The input to the pitch decoder$D_{p}\;\mathrm{i s}\;{\pmb Z}_{p}$and$\pmb{Z}_{\tau}$.The output of$D_{p}$is generated normalized pitch contour$\hat{P}$ .As for implementation details, Fig.2 shows the network architecture used in our experiments.



$$
\hat{\boldsymbol{S}}=D_{s}\left(\boldsymbol{Z}_{r},\boldsymbol{Z}_{p},\boldsymbol{Z}_{c},\boldsymbol{Z}_{t}\right),\quad\hat{\boldsymbol{P}}=D_{p}\left(\boldsymbol{Z}_{r},\boldsymbol{Z}_{p}\right)
$$

During training, the output of $D_{s}$tries to reconstruct the input spectrogram$s.$,the output of$D_{p}$ tries to reconstruct the 

![](paddle-structure-v3_images/img_in_image_box_624_147_1078_330.jpg)


Figure 2: The architecture of proposed model.


input normalized pitch contour P. Decoders are jointly trained with encoders by minimizing the reconstruction losses:

$$
\mathcal{L}_{\mathrm{s-r e c o n}}=\mathbb{E}\left[\|\hat{\pmb{S}}-\pmb{S}\|_{1}^{2}+\|\hat{\pmb{S}}-\pmb{S}\|_{2}^{2}\right]
$$

$$
\mathcal{L}_{\mathrm{p-r e c o n}}=\mathbb{E}\left[\|\hat{\pmb{P}}-\pmb{P}\|_{2}^{2}\right]
$$

#### 2.2. Adversarial mutual information learning 

As shown in Fig.1, we use common classifier $C_{1}$and adversarial speaker classifier$C_{2}$ to recognize the identity of speaker.The vCLUB [24] is used to compute the upper bound of MI for irrelevant information of the speaker. A measure of the dependence between two different variables can be formulated as:

$$
\mathcal{I}(X,Y)=\int_{X}\int_{Y}P(X,Y)\log\frac{P(X,Y)}{P(X)P(Y)}
$$

where $P(X)$and$P(Y)$are the marginal distributions of X and$Y$respectively, and$\dot{P(X,Y)}$denotes the joint distribution of$X$and$Y$ 



Gradient Reverse: Assumed the speaker information u is related to timbre $Z_{t}$only, while independent of rhyme$\pmb{Z}_{r}$pitch$Z_{p}$and content$Z_{\mathrm{c}}$.First, we aim to disentangle speakerirrelevant information$\{\mathbf{Z}_{r},\mathbf{Z}_{p},\mathbf{Z}_{c}\}$·from speaker relevant timber$Z_{t}$. Instead of directly minimizing$\mathcal{I}(\{\mathbf{Z}_{r},\mathbf{Z}_{p},\mathbf{Z}_{c}\},\mathbf{Z}_{t})$1,we can maximize$\mathcal{I}(\mathbf{Z}_{t},\vec{u)}$and minimize$\widehat{\mathcal{I}}(\{\dot{\dot{\mathbf{Z}}}_{r},\widehat{\dot{\mathbf{Z}}}_{p},\widehat{\dot{\mathbf{Z}_{c}}}\},\dot{u})$respectively, which can be implemented as common classifier$C_{1}$and adversarial speaker classifier$C_{2}$.As shown in Fig.2,the input of$C_{1}$is$Z_{t}$and the input of$C_{2}$is$\{\mathbf{\mathit{Z}}_{r},\mathbf{\mathit{Z}}_{p},\widetilde{\mathbf{\mathit{Z}}_{c}}\}$GRL [26] is inserted in$C_{2}$ as the adversarial classifier. The two classifiers can be formulated as 

$$
\begin{aligned}\mathcal{L}_{\text{com-cls}}\left(\boldsymbol{\theta}_{e_{c_{1}}},\boldsymbol{\theta}_{c_{1}}\right)&=-\sum_{k=1}^{K}\mathbb{I}(u==k)\log p_{k}^{\prime}\\\mathcal{L}_{\text{adv-cls}}\left(\boldsymbol{\theta}_{e_{c_{2}}},\boldsymbol{\theta}_{c_{2}}\right)&=-\sum_{k=1}^{K}\mathbb{I}(u==k)\log p_{k}\end{aligned}
$$

where I(·) is the indicator function, K is the number of speakers and u denotes speaker who produced speech x,$p_{k}$ is the probability of speaker k,$\theta_{e_{c_{1}}}$denotes the parameters of$E_{t}$, nd$\theta_{e_{c_{2}}}$denotes the parameters of$\{E_{r},E_{p},E_{c}\}.\;\theta_{c_{1}}$and$\theta_{c_{2}}$denote the parameters of$C_{1}$and$C_{2}$ respectively 

Mutual information: A vCLUB of mutual information is defined by:

$$
\begin{aligned}\mathcal{I}(\boldsymbol{X},\boldsymbol{Y})=&\mathbb{E}_{p(\boldsymbol{X},\boldsymbol{Y})}\left[\log q_{\theta}(\boldsymbol{Y}\mid\boldsymbol{X})\right]\\&-\mathbb{E}_{p(\boldsymbol{X})}\mathbb{E}_{p(\boldsymbol{Y})}\left[\log q_{\theta}(\boldsymbol{Y}\mid\boldsymbol{X})\right]\end{aligned}
$$

where $\begin{aligned}{\mathbf{X},\mathbf{Y}\in\{\mathbf{Z}_{r},\mathbf{Z}_{p},\mathbf{Z}_{c}\},q_{\theta}(Y|X)}\\ \end{aligned}$is a variational distribution with parameter θ to approximate$\overset{\cdot}{p}(Y|X)$ 1. The unbiased
