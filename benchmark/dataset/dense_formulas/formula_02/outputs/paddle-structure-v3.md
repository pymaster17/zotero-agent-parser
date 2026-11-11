FO predictor to guide the prior network. DiffSinger(Liu et al., 2022) introduces the diffusionbased(Ho et al., 2020) decoder for the highquality mel-spectrogram generation and proposed the shallow diffusion mechanism for faster inference. M4Singer(Zhang et al.) further publishes a multi-style, multi-singer Chinese song corpus with manually-annotated fine-grained music scores.

## 3 Diffusion Models 

Diffusion models(Sohl-Dickstein et al., 2015; Ho et al., 2020; Song et al., 2020) are a paradigm of generative methods that aim to approximate the end-point distribution (target distribution) of a Markow chain and have achieved impressive results in benchmark generative tasks(Dhariwal and Nichol, 2021). Diffusion models consist of two processes:

Diffusion Process The diffusion process gradually perturbs data $x_{0}\;\sim\;q(x_{0})$to pure noise with a Markov chain according to the variance schedule$\beta_{1},...,\beta_{T}$ :

$$
q(x_{1:T}|x_{0})=\prod_{t=1}^{T}q(x_{t}|x_{t-1}).
$$

Reverse Process The reverse process gradually denoises the latent variable $x_{T}\sim p(x_{T})$to the corresponding real data sample$x_{0};$ ,

$$
p_{\theta}(x_{0:T})=p(x_{T})\prod_{t=1}^{T}p_{\theta}(x_{t-1}|x_{t}),
$$

where $p_{\theta}(x_{t-1}|x_{t})$ are parameterized with a neural network and learned by optimizing the usual variational bound on negative log-likelihood:

$$
\begin{aligned}&E[-logp_{\theta}(x_{0})]\leq\\ &E_{q}[-logp(x_{T})-\sum_{t\geq1}log\frac{p_{\theta}(x_{t-1}|x_{t})}{q(x_{t}|x_{t-1})}]=\mathcal{L},\\&\mathcal{L}_{t-1}=\mathcal{D}_{KL}(q(x_{t-1}|x_{t},x_{0})||p_{\theta}(x_{t-1}|x_{t}))\\ \end{aligned}
$$

With different perturbation transition $q(x_{t}|x_{t-1})$ used, different diffusion models are defined:Gaussian Diffusion: Gaussian diffusion(Ho et al.,2020; Nichol and Dhariwal, 2021) is utilized in continuous data domains. Gaussian diffusion adopts the Gaussian noise for perturbation:

$$
\begin{aligned}q(x_{t}|x_{t-1})&=\mathcal{N}(x_{t};\sqrt{1-\beta_{t}}x_{t-1},\beta_{t}I),\\p(x_{t-1}|x_{t})&=\mathcal{N}(x_{t-1};\mu_{\theta}(x_{t},t),\Sigma_{\theta}(x_{t},t)).\end{aligned}
$$

With the parameterization introduced in (Ho et al..2020), Equation 3 can be further simplified and finally optimized with:

$$
E_{x_{0},\epsilon}[\frac{\beta_{t}^{2}}{2\sigma_{t}^{2}\alpha_{t}(1-\bar{\alpha}_{t})}||\epsilon-\epsilon_{\theta}(x_{t},t)||],
$$

where $\begin{array}{r}{\alpha_{t}=1-\beta_{t},\bar{\alpha}_{t}=\prod_{s=1}^{t}\alpha_{s}}\end{array}$. The neural network is trained to predict the "noise" ϵ from noisy input$x_{t}$ given timestep t. Gaussian diffusion has been widely utilized for image generation(Nichol and Dhariwal, 2021; Dhariwal and Nichol, 2021)and audio generation(Jeong et al., 2021; Huang et al., 2022b).



Multinomial Diffusion: Multinomial diffusion (Hoogeboom et al., 2021) is utilized in discrete data domains, which replaces Gaussian noise with random walking on discrete data space. The diffusion process can then be defined as:

$$
\begin{aligned}&q(x_{t}|x_{t-1})=\mathcal{C}(x_{t}|(1-\beta_{t})x_{t-1}+\beta_{t}/K),\\&q(x_{t}|x_{0})=\mathcal{C}(x_{t}|\bar{\alpha}_{t}x_{0}+(1-\bar{\alpha}_{t})/K)\\ \end{aligned}
$$

where C denotes a categorical distribution with probability parameters,$x_{t}\sim\{0,1\}^{K}$ $\beta_{t}$denotes the chance of resampling a category uniformly, and$\begin{array}{r}{\alpha_{t}=1-\beta_{t},\bar{\alpha}_{t}=\prod_{s=1}^{t}\alpha_{s}}\end{array}$. Using Equation$6.$ ,we can compute the categorical posterior:

$$
\begin{aligned}&q(x_{t-1}|x_t,x_0)=\mathcal{C}(x_{t-1}|\theta_{post}(x_t,x_0)),\\&\theta_{post}(x_t,x_0)=\tilde{\theta}/\sum_{k=1}^{K}\tilde{\theta_k},\\&\tilde{\theta}=[\alpha_t x_t+(1-\alpha_t)/K]\odot[\bar{\alpha}_{t-1}x_0+(1-\bar{\alpha}_{t-1})/K],\\&\quad(7)\\ \end{aligned}
$$

With the parameterization proposed in (Hoogeboom et al., 2021),$\begin{array}{r l}{p(x_{t-1}|x_{t})}&{{}=}\end{array}$ $\mathcal{C}(x_{t-1}|\theta_{p o s t}(x_{t},\hat{x_{0}}))$is utilized to approximate$q(x_{t-1}|x_{t},x_{0})$. And the neural network is trained to approximate$\hat{x_{0}}$from noisy sample$x_{t}$ given timestep t.



Though widely utilized in many data domains,diffusion models have never been utilized for pitch modeling. Furthermore, due to the existence of continuous FO parts and discrete UV parts in pitch contours(Wang et al., 2018), neither Gaussian diffusion nor multinomial diffusion alone can deal with pitch modeling. In this paper, we propose the first diffusion-based pitch modeling (P-DDPM), which incorporates Gaussian diffusion and multinomial diffusion in a single model and achieves better pitch modeling.
