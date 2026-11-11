Table 1: Evaluation results of different models. Speech naturalness and speaker similarity are results of MOS with 95% confidence intervals. ‘*’ denotes the proposed model. ‘w/o’ is short for ‘without’ in ablation study. ‘ $\mathcal{L}_{CLS}$’ denotes the  $\mathcal{L}_{com-cls}$ and  $\mathcal{L}_{adv-cls}$.



<table><tr><td>Methods</td><td>AutoVC</td><td>ClsVC</td><td>AdaIN-VC</td><td>VQVC+</td><td>VQMIVC</td><td>Our Model $^{{*}}$</td><td>w/o  $\mathcal{L}_{p-recon}$</td><td>w/o  $\mathcal{L}_{MI}$</td><td>w/o  $\mathcal{L}_{CLS}$</td></tr><tr><td>Naturalness</td><td>$2.42\pm0.13$</td><td>$2.82\pm0.14$</td><td>$2.38\pm0.15$</td><td>$2.68\pm0.13$</td><td>$3.70\pm0.13$</td><td>$3.82\pm0.13$</td><td>$3.59\pm0.13$</td><td>$3.47\pm0.13$</td><td>$1.81\pm0.18$</td></tr><tr><td>Similarity</td><td>$2.80\pm0.19$</td><td>$3.19\pm0.18$</td><td>$2.95\pm0.21$</td><td>$3.08\pm0.22$</td><td>$3.61\pm0.19$</td><td>$3.59\pm0.20$</td><td>$3.24\pm0.17$</td><td>$3.21\pm0.14$</td><td>$2.55\pm0.19$</td></tr><tr><td>MCD/(dB)</td><td>6.87</td><td>6.76</td><td>7.95</td><td>8.25</td><td>5.46</td><td>5.23</td><td>6.45</td><td>5.56</td><td>9.54</td></tr><tr><td>CER/(%)</td><td>32.69</td><td>42.90</td><td>29.09</td><td>38.17</td><td>10.08</td><td>9.60</td><td>19.63</td><td>6.91</td><td>65.00</td></tr><tr><td>WER/(%)</td><td>47.09</td><td>63.35</td><td>39.56</td><td>52.43</td><td>16.99</td><td>14.81</td><td>28.15</td><td>13.35</td><td>92.96</td></tr><tr><td>$\log F_0$ PCC</td><td>0.656</td><td>0.700</td><td>0.715</td><td>0.612</td><td>0.829</td><td>0.768</td><td>0.759</td><td>0.764</td><td>0.672</td></tr></table>

![](paddle-vl-1.6_images/img_in_chart_box_169_433_499_679.jpg)


Figure 4: The visualization of speaker embedding. None of these speakers appeared in training.


methods are shown in Table 1. It can be seen that our proposed model outperforms baseline systems on MCD. And our model achieves the lowest CER and WER among all methods, which shows the proposed method has better intelligibility with preserve the source linguistic content. In addition, our model achieves a higher  $\log F_{0}$ PCC, which shows the ability of our model in transforming and preserving the detailed intonation variations from source speech to the converted one.  $\log F_{0}$ PCC of VQMIVC is higher because the pitch information is directly fed to the decoder, without passing through the random resampling operation and pitch encoder.

Besides, Fig.4 illustrates timber embedding  $Z_t$ of different speakers visualized by tSNE method. There are 50 utterances sampled for every speaker to calculate the timbre representation. As can be seen, timber embeddings are separable for different speakers. In contrast, the timber embeddings of utterances of the same speaker are close to each other. The result indicates that our timber encoder  $E_t$ is able to extract timbre  $Z_t$ as speaker information  $u$.

To further evaluate the quality of one-shot VC on different speech representations, we use a well-known open-source toolkit, Resemblyzer $^{1}$, to make the fake speech detection test. On a scale of 0 to 1, the higher the score is, the more authentic the speech is. 50 utterances are used for each model. The average scores are shown in Fig.5. Our model performs well on one-shot VC on different speech representations.

##### 3.2.4. Ablation study

Moreover, we conduct ablation study that addresses performance effects from different learning losses in equation (10).

![](paddle-vl-1.6_images/img_in_chart_box_667_432_1011_692.jpg)


Figure 5: Results of fake speech detection. ‘P’, ‘T’ and ‘R’ denotes pitch, timbre and rhythm conversion respectively.


with results shown in the last three columns of Table 1. From the results, when the model is trained without the loss of pitch decoder  $D_{p}$ ( $\mathcal{L}_{p-recon}$) or vCLUB ( $\mathcal{L}_{MI}$), the model is still able to perform one-shot VC and outperforms most of the baseline models, but the speech naturalness and speaker similarity both decrease. When the losses of common classifier  $C_{1}$ and adversarial speaker classifier  $C_{2}$ ( $\mathcal{L}_{CLS}$) are removed, the results are poor and no longer perform the VC task well.

### 4. Conclusions

In this paper, based on the disentanglement of different speech representations, we propose an approach using adversarial mutual information learning for one-shot VC. To make the timbre information as similar as possible to the speaker, we use a common classifier of the timbre. Also, we use GRL to keep speaker-irrelevant information as separate from the speaker as possible. Then pitch and content information can be removed from rhyme information by random resampling. The pitch decoder ensures that the pitch encoder gets the correct pitch information. The vCLUB makes speaker-irrelevant information as separate as possible. We achieve proper disentanglement of rhythm, content, speaker and pitch representations and are able to transfer different representations style in one-shot VC separately. The naturalness and intelligibility of one-shot VC is improved by speech representation disentanglement (SRD) and the performance and robustness of SRD is improved by adversarial mutual information learning.

Acknowledgement: This work is supported by National Natural Science Foundation of China (62076144), National Social Science Foundation of China (13&ZD189) and Shenzhen Key Laboratory of next generation interactive media innovative technology (ZDSYS20210623092001004).
