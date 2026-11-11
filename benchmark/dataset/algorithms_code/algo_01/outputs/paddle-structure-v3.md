<|im_start|>system 

convert the provided text to speech reference to the following:
Text:
{{transcript of a clip from later in the recording}}

Speech:
{{that clip}}

convert the provided text to speech; the lines are separated by <laudio_separator|>
- synthesize each line in order and output <|audio_separator|> between adjacent audio 
segments<|im_end|>

<|im_start|>user 

It was late.

<|audio_separator|>

The hall was empty.

<|audio_separator|>

Nobody answered.<|im_end|>

<|im_start|>assistant 

<|voice|>{{line 1}}

<|audio_separator|>

{{line 2}}

<|audio_separator|>

{{line 3}}<|im_end|>

Figure 9: Stage 3: line-separated synthesis. The reference clip precedes the line instruction in the system turn. 


<|im_start|>system 

streaming speech continuation with one-chunk lookahead split by <lendofturn|><|im_end|>
<|im_start|>user 

It was late<|endofturn|>and the hall was empty.<|im_end|>

<|im_start|>assistant 

<|voice|>{{"It was late"}}<|im_end|>

<|im_start|>user 

and the hall was empty.<|endofturn|>Nobody answered.<|im_end|>

<|im_start|>assistant 

<|voice|>{{"and the hall was empty."}}<|im_end|>

<|im_start|>user 

Nobody answered.<|endofturn|><|im_end|>

<|im_start|>assistant 

<|voice|>{{"Nobody answered."}}<|im_end|>

Figure 10: Stage 3: streaming interleave.


The sequence of Figure 10 is for text that arrives in pieces. Each user turn holds the chunk to voice and,after <|endofturn|>, the chunk that follows, so the model knows what comes next while voicing the current chunk; an empty next chunk marks the last round. Chunks are consecutive spans of the transcript.

## B Prompt Examples 

Figures 11-14 render the main prompt formats in full. As in Appendix A, {{...}} stands for a span of audio frames. In the backbone stream, each frame occupies one position, entered as the fused embedding of its codes 0 and 1; codes 2–9 enter the decoder as side input (Section 2.3). The system instructions of the cloning, directing, and infilling prompts are shown exactly as used; all other text is illustrative, and long lines are broken at spaces for display. Loss applies only to assistant turns (Section 3, Conversation format), in a spoken turn to all ten codebooks of every supervised frame and to the closing <|im_end|>; the infilling format additionally weights its loss toward the seams (Appendix A). At inference, the prompt ends with the last <|voice|>, and the model generates frames until it emits <| im_end|>.



Figure 11 casts two voices from three reference clips. Speaker tokens are global to the request (Section 3,Conversation format). The identity in <|speaker: S|> is independent of the block number, so References 1 and
