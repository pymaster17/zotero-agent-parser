Table 1: Evaluation results of diferent models. Speech naturalness and speaker similarity are results of MOS with 95% confidence intervals.'*'denotes the proposed model.'w/o' is short for 'without' in ablation study.$ \mathbf{`}\mathcal{L}_{C L S}\mathbf{'}$denotes the$\mathcal{L}_{c o m-c l s}$and$\mathcal{L}_{a d v-c l s}$ 



<html><body><table><thead><tr><td>Methods Naturalness Similarity MCD/(dB) CER/(%) WER/(%) logF0 PCC</td><td>AutoVC 2.42±0.13 2.80±0.19 6.87 32.69 47.09 0.656</td><td>ClsVC 2.82±0.14 3.19±0.18 6.76 42.90 63.35 0.700</td><td>AdaIN-VC</td><td>2.38±0.15 2.95±0.21 7.95 29.09 39.56 0.715</td><td>VQVC+ 2.68±0.13 3.08±0.22 8.25 38.17 52.43 0.612</td><td>VQMIVC 3.70±0.13 3.61±0.19 5.46 10.08 16.99 0.829</td><td>Our Model* w/o 3.82±0.13 3.59±0.13 3.59±0.20 3.24±0.17 5.23 6.45 9.60 19.63 14.81 28.15 0.768 0.759</td><td>w/o $\mathcal{L}_{\mathrm{p-r e c o n}}*$</td><td>… w/o 3.47±0.13 1.81±0.18 3.21±0.14 2.55±0.19 5.56 9.54 6.91 65.00 13.35 92.96 0.764 0.672 $\mathcal{L}_{\mathrm{C L S}}{^*}$ $\mathcal{L}_{\mathrm{M I}}{}^{*}$</td></tr></thead><tbody><tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr><tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr><tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr><tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr><tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr><tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr></tbody></table></body></html>


![](paddle-structure-v3_images/img_in_chart_box_170_434_496_674.jpg)


Figure 4: The visualization of speaker embedding. None of these speakers appeared in training. 


methods are shown in Table 1. It can be seen that our proposed model outperforms baseline systems on MCD. And our model achieves the lowest CER and WER among all methods,which shows the proposed method has better intelligibility with preserve the source linguistic content. In addition, our model achieves a higher log $F_{0}$ PCC, which shows the ability of our model in transforming and preserving the detailed intonation variations from source speech to the converted one. LogF0 PCC of VQMIVC is higher because the pitch information is directly fed to the decoder, without passing through the random resampling operation and pitch encoder.



Besides, Fig.4 illustrates timber embedding $Z_{t}$of differnt speakers visualized by tSNE method. There are 50 utterances sampled for every speaker to calculate the timbre representation. As can be seen, timber embeddings are separable for different speakers. In contrast, the timber embeddings of utterances of the same speaker are close to each other. The result indicates that our timber encoder$E_{t}$is able to extract timbre$Z_{t}$ as speaker information u.



To further evaluate the quality of one-shot VC on different speech representations, we use a well-known open-source toolkit, Resemblyzer, to make the fake speech detection test.On a scale of O to 1, the higher the score is,the more authentic the speech is. 50 utterances are used for each model. The average scores are shown in Fig.5. Our model performs well on one-shot VC on different speech representations.

##### 3.2.4. Ablation study 

Moreover, we conduct ablation study that addresses perfor mance effects from different learning losses in equation (10),

![](paddle-structure-v3_images/img_in_chart_box_667_430_1006_692.jpg)


Figure 5: Results of fake speech detection.$P$ $^{\circ}T$and$^{\circ}R^{\prime}$ denotes pitch, timbre and rhythm conversion respectively.


with results shown in the last three columns of Table 1. From the results, when the model is trained without the loss of pitch decoder $D_{p}~(\mathcal{L}_{\mathrm{p-r e c o n}})$or vCLUB$(\mathcal{L}_{\mathrm{M I}})$,the model is still able to perform one-shot VC and outperforms most of the baseline models, but the speech naturalness and speaker similarity both decrease, When the losses of common classifier$C_{1}$and adversarial speaker classifier$\mathrm{\it C_{2}~(\mathcal{L}_{\mathrm{CLS}})}$ are removed, the results are poor and no longer perform the VC task well.

### 4. Conclusions 

In this paper, based on the disentanglement of different speech representations, we propose an approach using adversarial mutual information learning for one-shot VC. To make the timbre information as similar as possible to the speaker, we use a common classifier of the timbre. Also, we use GRL to keep speaker-irrelevant information as separate from the speaker as possible. Then pitch and content information can be removed from rhyme information by random resampling. The pitch decoder ensures that the pitch encoder gets the correct pitch information. The vCLUB makes speaker-irrelevant information as separate as possible. We achieve proper disentanglement ofrhythm,content, speaker and pitch representations and are abletotransfer differentrepresentationsstyle inone-shotVC separately. The naturalness and intellgibility of one-shot VC is improved by speech representation disentanglement (SRD) and the performance and robustness of SRD is improved by adversarial mutual information learning.



Acknowledgement: This work is supported by National Natural Science Foundation of China (62076144), National SocialScienceFoundationof China(13&ZD189)andShenzhen Key Laboratory of nextgeneration interactivemedia innovative technology (ZDSYS20210623092001004).
