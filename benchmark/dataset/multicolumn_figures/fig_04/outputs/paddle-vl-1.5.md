![](paddle-vl-1.5_images/img_in_image_box_112_155_1082_774.jpg)


Figure 2. Illustration of the architecture and pipeline of Spiking Diffusion Models. The SDDPM architecture is suitable for use on top of any existing diffusion models, where we inherit the most commonly used U-Net backbone and propose the Spiking U-Net. Our network consists of several Pre-spike Resblocks (colored in green), each of which contains spiking neurons (blue) and Conv-BatchNorm layers (orange). Given a random Gaussian noise input  $x_t$, it is converted into the spikes by an encoding layer and subsequently fed into the Spiking U-Net along with the time embeddings. The network transmits only spikes, represented by 0/1 vector. The output spikes  $S_{out}(t)$ are formed as a result of the accumulation of membrane potentials  $U(t)$ within the neuron under the influence of the consecutive input spikes  $S_{in}(t)$. Once the membrane potential exceeds the threshold  $V_{th}$, the neuron will generate a spike. Eventually, the output spikes are passed through a decoding layer to obtain the predicted noise  $\epsilon$, followed by N times denoising to restore the image  $x_0$.


hybrid GAN [43] also adopt SNN-ANN architecture. However, the aforementioned approaches rely on the ANNs, resulting in the entire model not being fully deployed on neuromorphic hardware. Spiking GAN [27] incorporates a fully SNN-based backbone and utilizes a time-to-first-spike coding scheme. Kamata et al. [22] introduce a fully spiking variational autoencoder (FSVAE), which samples images according to the Bernoulli distribution. Recently, Feng et al. [16] construct a spiking generative adversarial network with attention-scoring decoding for handling complex images, and Liu et al. [33] propose a spike-based vector quantized variational autoencoder (VQ-SVAE) to learn a discrete latent space for images. However, the primary limitation of existing spiking generative models is their low performance and poor generated image quality. These drawbacks hinder their competitiveness in the field of generative models, despite their low energy consumption. To tackle this issue, we introduce the Spiking Denoising Diffusion Probabilistic Model (SDDPM), which not only delivers substantial improvements over existing SNN-based generative models but also preserves the advantages of SNNs.



### 3. Background

#### 3.1. Spiking Neural Network

The spiking neural network is a bio-inspired algorithm that mimics the actual signaling process occurring in brains. Compared to the artificial neural network, it transmits sparse spikes instead of continuous representations, offering benefits such as low energy consumption and robustness. In this paper, we adopt the widely used Leaky Integrate-and-Fire (LIF  $[6,20]$) model, which effectively characterizes the dynamic process of spike generation and can be defined as:

$$
\tau\frac{\mathrm{d}V(t)}{\mathrm{d}t}=-\big(V(t)-V_{\mathrm{r e s e t}}\big)+I(t),
$$
