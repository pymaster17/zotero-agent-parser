FO predictor to guide the prior network. Diff-Singer(Liu et al., 2022) introduces the diffusionbased(Ho et al., 2020) decoder for the highquality mel-spectrogram generation and proposed the shallow diffusion mechanism for faster inference. M4Singer(Zhang et al.) further publishes a multi-style, multi-singer Chinese song corpus with manually-annotated fine-grained music scores.

## 3 Diffusion Models

Diffusion models(Sohl-Dickstein et al., 2015; Ho et al., 2020; Song et al., 2020) are a paradigm of generative methods that aim to approximate the end-point distribution (target distribution) of a Markow chain and have achieved impressive results in benchmark generative tasks(Dhariwal and Nichol, 2021). Diffusion models consist of two processes:

Diffusion Process The diffusion process gradually perturbs data $x _ { 0 } \ \sim \ q ( x _ { 0 } )$ to pure noise with a Markov chain according to the variance schedule $\beta _ { 1 } , . . . , \beta _ { T }$

$$
q ( \boldsymbol x _ { 1 : T } | \boldsymbol x _ { 0 } ) = \prod _ { t = 1 } ^ { T } q ( \boldsymbol x _ { t } | \boldsymbol x _ { t - 1 } ) .\tag{1}
$$

Reverse Process The reverse process gradually denoises the latent variable $x _ { T } \sim p ( x _ { T } )$ to the corresponding real data sample x0:

$$
p _ { \theta } ( x _ { 0 : T } ) = p ( x _ { T } ) \prod _ { t = 1 } ^ { T } p _ { \theta } ( x _ { t - 1 } | x _ { t } ) ,\tag{2}
$$

where $p _ { \theta } ( x _ { t - 1 } | x _ { t } )$ are parameterized with a neural network and learned by optimizing the usual variational bound on negative log-likelihood:

$$
\begin{array} { r l } & { E [ - l o g p _ { \theta } ( x _ { 0 } ) ] \le } \\ & { E _ { q } [ - l o g p ( x _ { T } ) - \displaystyle \sum _ { t \ge 1 } l o g \frac { p _ { \theta } ( x _ { t - 1 } | x _ { t } ) } { q ( x _ { t } | x _ { t - 1 } ) } ] = \mathcal { L } , } \\ & { \mathcal { L } _ { t - 1 } = \mathcal { D } _ { K L } ( q ( x _ { t - 1 } | x _ { t } , x _ { 0 } ) | | p _ { \theta } ( x _ { t - 1 } | x _ { t } ) ) } \end{array}\tag{3}
$$

With different perturbation transition $q ( x _ { t } | x _ { t - 1 } )$ used, different diffusion models are defined: Gaussian Diffusion: Gaussian diffusion(Ho et al., 2020; Nichol and Dhariwal, 2021) is utilized in continuous data domains. Gaussian diffusion adopts the Gaussian noise for perturbation:

$$
\begin{array} { r l } & { q ( x _ { t } | x _ { t - 1 } ) = \mathcal { N } ( x _ { t } ; \sqrt { 1 - \beta _ { t } } x _ { t - 1 } , \beta _ { t } I ) , } \\ & { p ( x _ { t - 1 } | x _ { t } ) = \mathcal { N } ( x _ { t - 1 } ; \mu _ { \theta } ( x _ { t } , t ) , { { \Sigma } _ { \theta } } ( { x } _ { t } , t ) ) . } \end{array}\tag{4}
$$

With the parameterization introduced in (Ho et al., 2020), Equation 3 can be further simplified and finally optimized with:

$$
E _ { x _ { 0 } , \epsilon } [ \frac { \beta _ { t } ^ { 2 } } { 2 \sigma _ { t } ^ { 2 } \alpha _ { t } ( 1 - \bar { \alpha } _ { t } ) } | | \epsilon - \epsilon _ { \theta } ( x _ { t } , t ) | | ] ,\tag{5}
$$

where $\begin{array} { r } { \alpha _ { t } = 1 - \beta _ { t } , \bar { \alpha } _ { t } = \prod _ { s = 1 } ^ { t } \alpha _ { s } } \end{array}$ . The neural network is trained to predict the "noise" € from noisy input $x _ { t }$ given timestep t. Gaussian diffusion has been widely utilized for image generation(Nichol and Dhariwal, 2021; Dhariwal and Nichol, 2021) and audio generation(Jeong et al., 2021; Huang et al., 2022b).

Multinomial Diffusion: Multinomial diffusion (Hoogeboom et al., 2021) is utilized in discrete data domains, which replaces Gaussian noise with random walking on discrete data space. The diffusion process can then be defined as:

$$
\begin{array} { r l } & { q ( x _ { t } | x _ { t - 1 } ) = { \mathcal C } ( x _ { t } | ( 1 - \beta _ { t } ) x _ { t - 1 } + \beta _ { t } / K ) , } \\ & { q ( x _ { t } | x _ { 0 } ) = { \mathcal C } ( x _ { t } | \bar { \alpha } _ { t } x _ { 0 } + ( 1 - \bar { \alpha } _ { t } ) / K ) } \end{array}\tag{6}
$$

where C denotes a categorical distribution with probability parameters, $x _ { t } \sim \{ 0 , 1 \} ^ { K } , \beta _ { t }$ denotes the chance of resampling a category uniformly, and $\begin{array} { r } { \alpha _ { t } = 1 - \beta _ { t } , \bar { \alpha } _ { t } = \prod _ { s = 1 } ^ { t } \alpha _ { s } } \end{array}$ . Using Equation $^ { 6 , }$ we can compute the categorical posterior:

$$
\begin{array} { r l } & { q ( x _ { t - 1 } \vert x _ { t } , x _ { 0 } ) = \mathcal { C } ( x _ { t - 1 } \vert \theta _ { p o s t } ( x _ { t } , x _ { 0 } ) ) , } \\ & { \theta _ { p o s t } ( x _ { t } , x _ { 0 } ) = \tilde { \theta } / \displaystyle \sum _ { k = 1 } ^ { K } \tilde { \theta } _ { k } , } \\ & { \tilde { \theta } = [ \alpha _ { t } x _ { t } + ( 1 - \alpha _ { t } ) / K ] \odot [ \bar { \alpha } _ { t - 1 } x _ { 0 } + ( 1 - \bar { \alpha } _ { t - 1 } ) / K ] , } \end{array}
$$

With the parameterization proposed in (Hoogeboom et al., 2021), $\begin{array} { r l } { p ( x _ { t - 1 } | x _ { t } ) } & { { } = } \end{array}$ $\mathcal { C } ( x _ { t - 1 } \vert \theta _ { p o s t } ( x _ { t } , \hat { x _ { 0 } } ) )$ is utilized to approximate $q ( x _ { t - 1 } | x _ { t } , x _ { 0 } )$ . And the neural network is trained to approximate $\hat { x _ { 0 } }$ from noisy sample $x _ { t }$ given timestep t.

Though widely utilized in many data domains, diffusion models have never been utilized for pitch modeling. Furthermore, due to the existence of continuous FO parts and discrete UV parts in pitch contours(Wang et al., 2018), neither Gaussian diffusion nor multinomial diffusion alone can deal with pitch modeling. In this paper, we propose the first diffusion-based pitch modeling (P-DDPM), which incorporates Gaussian diffusion and multinomial diffusion in a single model and achieves better pitch modeling.