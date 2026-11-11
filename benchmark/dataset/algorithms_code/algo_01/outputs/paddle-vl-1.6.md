<lim_start|>system
convert the provided text to speech reference to the following:

Text:
{{transcript of a clip from later in the recording}}

Speech:
{{that clip}}

convert the provided text to speech; the lines are separated by <|audio_separator|>
- synthesize each line in order and output <|audio_separator|> between adjacent audio
segments<|im_end|>
<lim_start|>user
It was late.
<|audio_separator|>
The hall was empty.
<|audio_separator|>
Nobody answered.<|im_end|>
<lim_start|>assistant
<voice|>{line 1}}
<|audio_separator}|
{{line 2}}
<|audio_separator}|
{{line 3}}

Figure 9: Stage 3: line-separated synthesis. The reference clip precedes the line instruction in the system turn.

<lim_start|>system
streaming speech continuation with one-chunk lookahead split by <|endofturn|><lim_end|>
<lim_start|>user
It was late<|endofturn|>and the hall was empty.<lim_end|>
<lim_start|>assistant
<voice|�{|"It was late"}><lim_end|>
<lim_start|>user
and the hall was empty.<|endofturn|>Nobody answered.<lim_end|>
<lim_start|>assistant
<voice|ʄ{|"and the hall was empty."}<lim_end|>
<lim_start|>user
Nobody answered.<|endofturn|><lim_end|>
<lim_start|>assistant
<voice|ʄ{|"Nobody answered."}<lim_end|>

Figure 10: Stage 3: streaming interleave.


The sequence of Figure 10 is for text that arrives in pieces. Each user turn holds the chunk to voice and, after <|endof turn|>, the chunk that follows, so the model knows what comes next while voicing the current chunk; an empty next chunk marks the last round. Chunks are consecutive spans of the transcript.

## B Prompt Examples

Figures 11–14 render the main prompt formats in full. As in Appendix A,  $\{\{\dots\}\}$ stands for a span of audio frames. In the backbone stream, each frame occupies one position, entered as the fused embedding of its codes 0 and 1; codes 2–9 enter the decoder as side input (Section 2.3). The system instructions of the cloning, directing, and infilling prompts are shown exactly as used; all other text is illustrative, and long lines are broken at spaces for display. Loss applies only to assistant turns (Section 3, Conversation format), in a spoken turn to all ten codebooks of every supervised frame and to the closing  $<|\text{im\_end}|>$; the infilling format additionally weights its loss toward the seams (Appendix A). At inference, the prompt ends with the last  $<|\text{voice}|>$, and the model generates frames until it emits  $<|\text{im\_end}|>$.

Figure 11 casts two voices from three reference clips. Speaker tokens are global to the request (Section 3, Conversation format). The identity in <|speaker:S|> is independent of the block number, so References 1 and 2 are independent of the block number.
