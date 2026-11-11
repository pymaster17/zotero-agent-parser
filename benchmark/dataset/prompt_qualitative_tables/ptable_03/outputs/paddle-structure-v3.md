GPT-4 Instruction Prompt 
Task: As a GPT-4 based lyrics transcription post-processor,your task is to analyze multiple ASR model-generated versions of a song's lyrics and determine the most accurate version closest to the true lyrics. Also filter out invalid lyrics when all predictions are nonsense.
Input: The input is in JSON format:{"prediction_1": "linel;line2;…",…}
Output: Your output must be strictly in readable JSON format without any extra text:"reasons": "reasonl;reason2;…","closest_prediction":<key_of_prediction>
"output":"linel;line2..."}
Requirements: For the "reasons"field,you have to provide a reason for the choice of the "closest_prediction" field. For the "closest_prediction" field, choose the prediction key that is closest to the true lyrics. Only when all predictions greatly differ from each other or are completely nonsense or meaningless, which means that none of the predictions is valid,fill in "None" in this field. For the "output" field, you need to output the final lyrics of closest_prediction. If the "closest_prediction" field is "None", you should also output "None"in this field. The language of the input lyrics is English 

Table 1. Instruction prompt for GPT-4 contextualized post-processing. We decompose this task into three consecutive phases, inspired by Chain-of-Thought prompting.Note that lines in blue indicate additional prompts used exclusively for multilingual dataset construction.


ing in Whisper, the transcription predictions vary with each run, leading to fluctuations in evaluation metrics. To reduce this variance and enhance overall accuracy, we generate 3 to 5 predictions for each input music under identical settings and employ ChatGPT as an expert in lyrics to ensemble these multiple predictions.



The crux of the problem lies in designing an effective prompt for ChatGPT to accomplish the ensemble task reasonably. As shown in Table 1, we first assign ChatGPT the role of a transcription post-processor, indicating that its task is to analyze multiple lyric transcription results and select the one it deems most accurate. We then stipulate that both input and output should be in JSON format to facilitate structured processing and provide detailed descriptions for each output field.



Drawing on the Chain-of-Thought in large language models for reasoning, we devised a concise thought chain for ChatGPT that decomposes lyrics post-processing into three consecutive phases. This involves first having ChatGPT analyze multiple lyric inputs and provide reasons for selection, then making a choice, and finally outputting the chosen lyric prediction. We test this approach using GPT 3.5 and the newly released GPT-4. The results demonstrate that using the analysis-selection-prediction prompt for ChatGPT's inference effectively enhances the final transcription results, with GPT-4 exhibiting a noticeably superior performance compared to GPT-3.5.

### 3.3 Multilingual Lyrics Transcription Dataset 

Building upon the exceptional performance of the proposed framework in lyric transcription tasks, we further extend it to the challenging task of multilingual lyric tran


<html><body><table><tr><td>Dataset DSing [8] MUSDB18 [17] DALI-train [14]</td><td>Languages 1 (en) 1(en) 1 (en) 30*</td><td>Songs 4,324 82 3,913</td><td>Lines 81,092 2,289 180,034</td><td>Duraion 149.1h 4.6h 208.6h</td></tr><tr><td>DALI-full [14] MulJam (Ours)</td><td></td><td>5,358* 6,031</td><td>182,429</td><td>381.9h</td></tr><tr><td></td><td>6</td><td></td><td></td><td></td></tr><tr><td></td><td></td><td></td><td></td><td></td></tr><tr><td></td><td></td><td></td><td></td><td></td></tr><tr><td></td><td></td><td></td><td></td><td></td></tr></table></body></html>


Table 2. Comparison between different lyrics transcription datasets. Our model operates with a longer window (~30s)resulting in fewer lines compared to other datasets.


scription, introducing the first large-scale, weakly supervised, and copyright-free multilingual lyric transcription dataset. We utilize the publicly available MTG-Jamendo dataset for music classification, which comprises 55,000full audio tracks, 195 tags, and music in various languages.

Since the MTG dataset contains a considerable proportion of non-vocal music, we first employ PANNs [10], a large-scale pre-trained audio pattern recognition model, to detect audio events and filter out non-vocal music with vocal-related tag probabilities below a predefined threshold. This filtering method eliminates approximately 60%of the music, thereby substantially reducing the time and resources required for dataset construction. We then utilize Whisper to transcribe lyrics from the music.

As the music in the MTG dataset encompasses multiple languages, we first utilize the Language Identification module within Whisper to predict the language of input music. Based on the predicted language, we translate the prefix prompt "lyrics:" into the corresponding language for input, e.g., "paroles" in French, and "liedtext" in German.After obtaining the transcription results, we discard lyrics that are too short or too long. When ensembling the prediction results with ChatGPT, we also incorporate the language of lyrics as an input condition in the prompt. Given the prevalence of nonsensical content in the transcription results, we additionally require ChatGPT to evaluate the validity of the transcribed lyrics in the prompt. If all input lyrics are deemed nonsensical, e.g., all special Unicode characters, or extremely divergent, the transcription result for that piece of music is considered invalid and discarded.

To prepare the dataset for training, it is essential to conduct line-level annotation. Timestamps can be obtained from the output of Whisper by aligning the lyrics both before and after ChatGPT processing. For the alignment of strings,the Levenshtein distance [43] is employed. To exclude aligned lines of lower confidence, the distance is normalized, setting a threshold at 0.2. The quality of annotation is further enhanced through two subsequent filtering stages. In the first stage, lines that exhibit unusually high character rates, exceeding 37.5 Hz, are eliminated.The second stage encompasses another Whisper iteration;segments yielding a transcription of "Thank you." are excluded. These segments, which typically represent instrumental sections, are believed to originate from Whisper's training on data similar to video transcripts.

Following the construction process outlined above,we ultimately obtained a multilingual lyric transcription dataset, MulJam, consisting of 6.031 songs with 182,429
