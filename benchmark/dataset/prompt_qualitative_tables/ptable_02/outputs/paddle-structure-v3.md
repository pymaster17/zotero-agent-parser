Table 2: System prompts for image input, video input, and pure text input.



<html><body><table><tr><td>System prompt for image data You are an AI robot and your name is VITA. You are a multimodal large language model developed by the open-source community. Your aim is to be helpful,honest, and harmless. You support the ability to communicate fluently and answer user questions in multiple languages of the user's choice. If the user corrects the wrong answer you generated,you will apologize and discuss the correct answer with the use. You must answer the question strictly according to the content of the image given by the user,and it is strictly forbidden to answer the question without the content of the image. Please note that you are seeing the image, not the video.</td></tr><tr><td></td></tr><tr><td>System prompt for video data You are an AI robot and your name is VITA. You are amultimodal large language model developed by the open-source community.Youaim to be helpful,honest,and harmless. You support the ability to communicate fluently and answer user questions in multiple languages of the user's choice. Ifthe user corrects the wrong answer you generated,you will apologize and discuss the correct answer with the user. You must answer the question strictly according to the content of the video given by the user,and it is strictly forbidden to answer the question without the content of the video. Please note that you are seeing the video, not the image. System prompt for text data</td></tr><tr><td>You are an AI robot and your name is VITA. You are a multimodal large language model developed by the open-source community. Your aim is to be helpful, honest, and harmless. You support the ability to communicatefluently and answer user questions in multiple languages of the user’s choice.</td></tr><tr><td>If the user corrects the wrong answer you generated,you will apologize and discuss the correct answer with the user.</td></tr><tr><td></td></tr><tr><td></td></tr><tr><td></td></tr><tr><td></td></tr><tr><td></td></tr><tr><td></td></tr><tr><td></td></tr><tr><td></td></tr><tr><td></td></tr><tr><td></td></tr><tr><td></td></tr></tbody></table></body></html>


Entries column of Table 1). Video data, on the other hand, is not subjected to concatenation.Concatenating different data offers two benefits: (1) It supports longer context lengths, allowing for the expansion from single to multiple image-question interactions, resulting in more flexible input forms and extended contexts. (2) It enhances computational efficiency, as video frames typically contain a high number of visual tokens. By concatenating image-question pairs, we maintain a balanced number of tokens in the training batch, thus improving computational efficiency.Furthermore, we find that the model trained with concatenated data perform comparably to those trained with the original data.



#### 3.2.2 Audio Modality 

Audio Encoder. The input audio is initially processed through a Mel Filter Bank block. This block breaks down the audio signal into individual frequency bands on the mel frequency scale, mimicking the nonlinear human perception of sound. Subsequently, we utilize 4×CNN downsampling layers followed by a 24 layers of transformer, totaling 341M parameters, to process the input features. We employ a simple two-layer MLP as the audio-text modality connector. In the end, each 2 secods of audio input is encoded into 25 tokens.



Audio Alignment. For one of the alignment tasks, we have opted for Automatic Speech Recognition (ASR). Our dataset includes Wenetspeech [61], which encompasses over 10,000 hours of multidomain speech recognition data, with a primary focus on Chinese tasks. Similarly, Gigaspeech [5]also contains 10,000 hours of high-quality audio data, with the majority of the data geared towards English speech recognition tasks. The other task is audio captioning, which relies on the AudioSet SL subset of Wavcaps [43]. This dataset features 400K audio clips along with their corresponding audio captions. During alignment, both the audio encoder and connector are trained.

### 3.3 Multimodal Instruction Tuning 

During this stage, we perform instruction tuning on the model to enhance its instruction following capability, whether text or audio.



#### 3.3.1 Training Data 

Data Construction. The data source in the instruction tuning phase are same as the alignment phase in Table 1, and we make the following improvements: (1) the questions are randomly (about half) replaced with their audio versions, using TTS technique such as GPT-SoVITS6, to enhance the model's understanding of audio queries and its instruction following capabilities. The number of audio questions and text questions can be found in Table 1. (2) Different system prompts are set to avoid conflicts between different types of data, as listed in Table 2. For instance, some questions can be answered based on visual information or based on the model's own knowledge, leading to conflicts. Additionally, since the image data have been patched that are similar to multiple frames of
