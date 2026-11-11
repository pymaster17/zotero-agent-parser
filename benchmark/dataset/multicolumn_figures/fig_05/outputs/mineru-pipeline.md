![](mineru-pipeline_images/0732a4b32cda02e865e566eaa39ed16438be8b541d6c4cfd440d7e68b389b6cd.jpg)  
Fig. 3. LSD results by masking strategies in the pre-training.

![](mineru-pipeline_images/6dcc6114963a2f14416108a2e346be1d908444677af7e69956647b3fda6ac9c8.jpg)  
(a) 4 kHz

![](mineru-pipeline_images/91c3329b9f3e5fe4d6f15b8974d63ab08df6d6e31483cf392daa673897ad811d.jpg)

![](mineru-pipeline_images/55f0e637faff758728aeadc1dd2663a4acd6f8b26e1d28299155536872202117.jpg)  
(c) 12 kHz

(b) 8 kHz  
![](mineru-pipeline_images/678874723f23522779e32a6817c6bb2469073b78aba50a585ce493fd5138c6e6.jpg)  
(d) 16 kHz  
Fig. 4. LSD-HF results by masking strategies in the downstream task

we measure the LSD between the reconstructed and ground truth Mel-spectrograms. Fig. 3 shows that pre-training the MAE with a high ratio (80%) of random masking results in a lower reconstruction error than other masking strategies, as in the classification task [10]. Hence, we use the pre-trained MAE with a high ratio (80%) of random masking for the downstream task.

2) Fine-Tuning: For audio super-resolution, we explore various masking strategies, as shown in Fig. 4. The results show that upper-band masking is an appropriate method for reconstructing the missing part of a Mel-spectrogram. We observe that the model fine-tuned with upper-band masking can only fill in the Mel-spectrogram above a certain band. We also observe that model fine-tune with a high ratio of upper-band masking show a performance decline for audio with a 16 kHz sampling rate. The reason is that the encoder in Fre-Painter, which is a ViT, receives Mel-spectrograms split into patches as input. During training, the network corresponding to the masked areas is continuously trained to encode only the masked values. However, in the inference process, the 16 kHz Mel-spectrogram has real values in the areas that were previously masked. Consequently, the encoder receives new values as input that it has not seen during training. This leads to improper encoding and a decline in the model's performance. Therefore, we propose a mix-ratio masking strategy, which can more accurately reconstruct audio across any sampling rates audio. We compare our mix-ratio masking strategy with two different methods. The first method, mix-ratio v1, randomly selects the pre-defined ratios of 25%, 50%, and 75%. The second method, mix-ratio v2, randomly selects ratios between 0% and 75%. From results shown in Fig. 5, we can observe that mix-ratio v2 outperforms the other methods on average. Therefore, we ultimately adopt mix-ratio v2.

![](mineru-pipeline_images/9aa72116a693ccdd72ae62329dbab130843c5a069a5dbf0d271187fbd36e38de.jpg)  
Fig. 5. LSD-HF results by masking ratio in the downstream task.

## B. Evaluation of Audio Super-Resolution

Our evaluation was conducted in two stages, depending on the target sampling rate. In the initial experiment, with the target sampling rate designated at 24 kHz, we validated the capability of Fre-Painter to correctly execute audio super-resolution. As a baseline, we used HiFi-GAN [54], which is a generator of Fre-Painter, and NU-Wave 2 [7]. NU-Wave 2 [7] was trained by modifying its original target sampling rate from 48 kHz to 24 kHz, based on the official implementation. Note that NU-Wave [7] can upsample from 6 kHz. For a fair comparison, MOS is conducted only for input sampling rate above 8 kHz

In the second experiment, we extended Fre-Painter to enable upsampling up to 48 kHz and conducted a performance comparison with other models. For this phase, we used the official implementations and checkpoints provided. VoiceFixer [6], NVSR [26], and AudioSR [38], which are trained with a target sampling rate of 44.1 kHz, are evaluated with 44.1 kHz audio as target. This information is provided for reference purposes. MOS is conducted on audio suer-resolution results from 12 kHz to 48 kHz.

Experiments are conducted at various sampling rates. Tables I and II present that Fre-Painter can successfully perform audio super-resolution from input audio of various sampling rates. Furthermore, Tabels III and IV exhibit that Fre-Painter outperforms the other models in terms of the LSD, LSD-HF, ViSQOL, and MOS. Because Fre-Painter uses a Mel-spectrogram as an input for the downstream task, it shows a slightly higher error rate in terms of the LSD-LF compared to NU-Wave 2 [7] and UDM+ [37], which use a waveform as an input. Hence, there is room for improvement in the performance by utilizing a low-resolution waveform additionally. The results of audio super-resolution can be seen in Fig. 6. For comparison, we selected NU-Wave 2 [7], which has the best LSD-HF metric among models with a target sampling rate of 48 kHz.

## C. Comparison of Inference Speeds

Diffusion-based generative models require a iterative process to produce high-quality audio waveform, which inherently results in slower inference speeds. In contrast, as shown in