![](paddle-structure-v3_images/img_in_chart_box_264_159_955_370.jpg)


Table 7: Win rate gap of I2V models. The values in the table represent the proportion of instances in which the $\mathtt{W a n-}\mathbf{I}2\mathbf{V}$ model was preferred in pairwise comparisons against other models, relative to the total number of comparisons conducted. 


Our empirical observations reveal that relying solely on frame-level information is inadequate for achieving optimal performance in specific tasks, such as image-to-video generation, video continuation, and first-last frame transformation.



This insight indicates that while the pre-trained model offers a foundational framework for framebased video generation, it lacks the requisite contextual and semantic depth to fully capture the temporal consistency of dynamic video sequences, particularly when the number of conditioning frames is highly limited.



To address this limitation, during the SFT stage, we incorporated an image encoder to extract image features through decoupled cross-attention (Ye et al., 2023) like (Guo et all., 2024a), providing global contextual information to enhance the model's capacities. We conducted experiments based on two pre-trained checkpoints at 480p and 720p resolutions, covering the training of image-to-video generation, video continuation, and first-last frame transformation tasks.

Similarly to human evaluation for our T2V model, we benchmark our I2V model against state-of-theart techniques to provide a comprehensive comparison focusing on key aspects such as visual quality,motion quality, and matching. The results shown as Table 7 demonstrate that our model performs favorably across all dimensions evaluated. Fig. 19 and Fig. 20 present additional visualizations of our I2V model, offering a clear illustration of its superior performance in animating images into high-quality videos.



### 5.2 UNIFIED VIDEO EDITING 

The foundational pre-trained models for text-to-image and text-to-video generation have facilitated the expansion of various downstream tasks and applications, including repainting (Ai, 2022; Zhou et al.,2023),editing (Meng et all.,2021; Brooks et all.,2023; Zhang et all.,2023a; Wang et all.,2023b;Weietal,224b),controllablegnration(hanetal.22b;Jiangetal,24;Wangetal,4,customized generation (Chen et al.,2023b; Wei et al.,2025), frame reference generation (Yang et al.,2025b; Guo et al.,2024a), efficient generation (Wang et al.,2023c; Yuan et al.,2024a; Liu et al.,2024b), and ID-referenced video synthesis (Pan et al.,2024; Yuan et al.,2025; Liu et al.,2025a).To enhance task flexibility and minimize the overhead associated with deploying multiple models,researchers have increasingly focused on developing unified model architectures (Tan et al., 2024;Chen et al., 2024), such as ACE (Han et al., 2025; Mao et all., 2025) and OmniGen (Xiao et al..2024). These unified architectures aim to integrate diverse tasks within a single image model, thereby facilitating the creation of various application workflows while maintaining ease of use. In the domain of video, the collaborative transformations in both temporal and spatial dimensions suggest that leveraging a unified model can unlock limitless possibilities for video creation.

In our previous work, VACE (Jiang et all., 2025), we introduced a unified framework for controllable video generation and editing, addressing tasks such as reference-to-video generation, video-to-video editing, and masked video-to-video editing. Building upon the pre-trained model of Wan, we integrate multiple modalities, including images and videos for editing, references, and masks, into the Video Condition Unit (VCU) to support diverse input formats. VACE employs a concept decoupling strategy that enables the model to identify which aspects should be retained and which should be modified.
