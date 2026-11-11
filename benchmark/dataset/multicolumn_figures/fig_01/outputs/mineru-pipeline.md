![](mineru-pipeline_images/75ddb1df907a1a59d83e4e3f4dda780db81037defa7b52a750069e0a23ce2a78.jpg)  
Figure 1: Framework of proposed model. 'Pitch Cont.' is short for the normalized pitch contour. Rhythm block with holes represents not all the rhythm information. Signals are represented as blocks to denote their information components.

## 2. Proposed Approach

We aim to perform one-shot VC effectively by SRD. In this section, we first describe our system architecture. Then we introduce the adversarial mutual information learning and show how one-shot VC on different speech representation is achieved.

## 2.1. Architecture of the proposed system

As shown in Fig.1, the architecture of the proposed model is composed of six modules: rhythm encoder, pitch encoder, content encoder, timbre encoder, pitch decoder and speech decoder.

Speech representation encoders: Inspired by SpeechSplit [25], the rhythm encoder $E _ { r } .$ pitch encoder $E _ { p } ,$ content encoder $E _ { c }$ have the same structure, which consists of a stack of $5 \times 1$ convolutional layers and a stack of bidirectional long short-term memory (BiLSTM) layers. Besides mel-spectrogram, the pitch contour also carries information of rhythm [15]. Before the input mel-spectrogram $\pmb { S }$ and normalized pitch contour P are fed to the content encoder and pitch encoder, random resampling [23] operation along the time dimension is performed to remove rhythm information. The model only relies on the rhythm encoder to recover the rhythm information. The speaker encoder [5] $E _ { t }$ is used to provide global speech characteristics to control the speaker identity. Denote the random resampling operation as $R \bar { R } ( \cdot )$ , then we have:

$$
\begin{array} { r } { \pmb { Z } _ { r } = E _ { r } ( \pmb { S } ) , \quad \pmb { Z } _ { c } = E _ { c } ( R R ( \pmb { S } ) ) , } \\ { \pmb { Z } _ { t } = E _ { t } ( \pmb { S } ) , \quad \pmb { Z } _ { p } = E _ { p } ( R R ( \pmb { P } ) ) } \end{array}\tag{1}
$$

Decoders: The speech decoder $D _ { s }$ takes the output of all encoders as its input, and outputs speech spectrogram $\hat { S } .$ The input to the pitch decoder $D _ { p }$ is $Z _ { p }$ and $\boldsymbol { Z _ { r } }$ . The output of $D _ { p }$ is generated normalized pitch contour $\hat { P } .$ As for implementation details, Fig.2 shows the network architecture used in our experiments.

$$
\hat { \pmb { S } } = D _ { s } \left( \pmb { Z } _ { r } , \pmb { Z } _ { p } , \pmb { Z } _ { c } , \pmb { Z } _ { t } \right) , \quad \hat { \pmb { P } } = D _ { p } \left( \pmb { Z } _ { r } , \pmb { Z } _ { p } \right)\tag{2}
$$

During training, the output of $D _ { s }$ tries to reconstruct the input spectrogram S, the output of $D _ { p }$ tries to reconstruct the

![](mineru-pipeline_images/951f4b8322ee3d8a27d974ce90237ce22a57bf9b89686829317b86ea445f90db.jpg)  
Figure 2: The architecture of proposed model.

input normalized pitch contour P. Decoders are jointly trained with encoders by minimizing the reconstruction losses:

$$
\mathcal { L } _ { \mathrm { s - r e c o n } } = \mathbb { E } \left[ \| \hat { \pmb { S } } - \pmb { S } \| _ { 1 } ^ { 2 } + \| \hat { \pmb { S } } - \pmb { S } \| _ { 2 } ^ { 2 } \right]\tag{3}
$$

$$
\mathcal { L } _ { \mathrm { p - r e c o n } } = \mathbb { E } \left[ \| \hat { P } - P \| _ { 2 } ^ { 2 } \right]\tag{4}
$$

## 2.2. Adversarial mutual information learning

As shown in Fig.1, we use common classifier $C _ { 1 }$ and adversarial speaker classifier $C _ { 2 }$ to recognize the identity of speaker. The vCLUB [24] is used to compute the upper bound of MI for irrelevant information of the speaker. $\mathbf { A }$ measure of the dependence between two different variables can be formulated as:

$$
{ \mathcal { T } } ( X , Y ) = \int _ { X } \int _ { Y } P ( X , Y ) \log { \frac { P ( X , Y ) } { P ( X ) P ( Y ) } }\tag{5}
$$

where $P ( X )$ and $P ( Y )$ are the marginal distributions of X and $Y$ respectively, and $P ( X , Y )$ denotes the joint distribution of X and Y.

Gradient Reverse: Assumed the speaker information u is related to timbre $\boldsymbol { Z } _ { t }$ only, while independent of rhyme $Z _ { r }$ pitch $Z _ { p }$ and content $\scriptstyle z _ { c }$ . First, we aim to disentangle speakerirrelevant information $\{ Z _ { r } , Z _ { p } , Z _ { c } \}$ from speaker relevant timber $\scriptstyle { Z _ { t } }$ . Instead of directly minimizing ${ \mathcal { T } } ( \{ Z _ { r } , Z _ { p } , Z _ { c } \} , Z _ { t } )$ we can maximize $\mathcal { T } ( Z _ { t } , u )$ and minimize $\mathcal { T } ( \{ Z _ { r } , Z _ { p } , Z _ { c } \}$ , u) respectively, which can be implemented as common classifier $C _ { 1 }$ and adversarial speaker classifier $C _ { 2 } .$ As shown in Fig.2, the input of $C _ { 1 }$ is $\scriptstyle { Z _ { t } }$ and the input of $C _ { 2 }$ is $\{ Z _ { r } , Z _ { p } , Z _ { c } \}$ GRL [26] is inserted in $C _ { 2 }$ as the adversarial classifier. The two classifiers can be formulated as:

$$
\begin{array} { l } { { \displaystyle \mathcal { L } _ { \mathrm { c o m - c l s } } \left( \pmb { \theta } _ { e _ { c _ { 1 } } } , \pmb { \theta } _ { c _ { 1 } } \right) = - \sum _ { k = 1 } ^ { K } } \mathbb { I } ( u = = k ) \log p _ { k } ^ { \prime } }  \\ { { \displaystyle \mathcal { L } _ { \mathrm { a d v - c l s } } \left( \pmb { \theta } _ { e _ { c _ { 2 } } } , \pmb { \theta } _ { c _ { 2 } } \right) = - \sum _ { k = 1 } ^ { K } } \mathbb { I } ( u = = k ) \log p _ { k } }  \end{array}\tag{6}
$$

where $\mathbb { I } ( \cdot )$ is the indicator function, K is the number of speakers and u denotes speaker who produced speech x, pk is the probability of speaker $k , \theta _ { e _ { c _ { 1 } } }$ denotes the parameters of $E _ { t }$ , and $\theta _ { e _ { c _ { 2 } } }$ denotes the parameters of $\{ E _ { r } , E _ { p } , \bar { E } _ { c } \} . \ \theta _ { c 1 }$ and $\theta _ { c _ { 2 } }$ denote the parameters of $C _ { 1 }$ and $C _ { 2 }$ respectively.

Mutual information: A vCLUB of mutual information is defined by:

$$
\begin{array} { r l } & { { \mathscr { T } } ( X , Y ) = \mathbb { E } _ { p ( X , Y ) } \left[ \log q _ { \theta } ( { Y } \mid X ) \right] } \\ & { \phantom { { \mathscr { T } } } - \mathbb { E } _ { p ( X ) } \mathbb { E } _ { p ( Y ) } \left[ \log q _ { \theta } ( { Y } \mid X ) \right] } \end{array}\tag{7}
$$

where $X , Y \in \{ Z _ { r } , Z _ { p } , Z _ { c } \} , q _ { \theta } ( Y | X )$ is a variational distribution with parameter θ to approximate $\overset { \cdot } { p } ( \boldsymbol { Y } \vert \boldsymbol { X } )$ . The unbiased