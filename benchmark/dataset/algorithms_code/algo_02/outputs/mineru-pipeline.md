Algorithm 2 Simplified Sampling Algorithm (Xt in Frequency Domain)   
Require:   
1: nn\_model: pre-trained neural network model   
2: C: conditional input   
3: $\{ t _ { i } \} _ { i = 0 } ^ { N } \mathrm { . }$ time steps where $0 = t _ { 0 } < t _ { 1 } < . . . < t _ { N } = 1$   
Ensure:   
4: Generated audio waveform wave   
5:   
6: $X _ { 0 } \sim \mathcal { N } ( 0 , 1 ) ^ { [ d , F ] }$ // Initialize with Gaussian noise   
7: $X _ { t } ^ { \boldsymbol { \mathsf { f } } } \gets X _ { 0 }$   
8:   
9: for i ← 0 to N − 1 do   
10: $d t \gets t _ { i + 1 } - t _ { i }$ // Calculate step interval   
11: v't 1 ← nn\_model.predict $( X _ { t } ^ { \boldsymbol { \mathsf { f } } } , t _ { i } , C )$   
12: $X _ { t } ^ { \boldsymbol { \mathsf { f } } }  X _ { t } ^ { \boldsymbol { \mathsf { f } } } + v _ { t } ^ { \boldsymbol { \mathsf { f } } } \cdot d t$ // Euler step   
13: end for   
14:   
15: $X _ { 1 } \gets X _ { t } ^ { \dagger }$   
16: wave $ \operatorname { I S T F T } ( X _ { 1 } )$   
17:   
18: return wave

## Detailed Algorithm 2: Sample Frequency Domain

```diff
def sample_freq_domain(model, mel, ts):
111
2
3 :param model: A pre-trained frequency-domain RFWave model.
4 :param mel: A batch of mel-spectrogram data, [batch_size, channels
, num_frames].
5 :param ts: The selected sampling time points.
6 :return: The reconstructed audio waveform, [batch_size, num_frames
* hop_length].
7 1 11
8 batch_size, num_frames = mel.shape[0], mel.shape[2]
9 noise_in_f = torch.randn([batch_size, model.n_fft + 2,num_frames])
10 noise_in_f = model.get_subband(noise_in_f)
11 mel = torch.repeat_interleave(mel, model.num_bands, 0)
12
13 z_in_f = noise_in_f
14 vs = [] # used for selecting sampling time points
15 for i in range(len(ts) - 1):
16 t = ts[i]
17 dt = ts[i + 1] - ts[i]
18 # the model runs at frame-level feature.
19 v_in_f = model.predict(z_in_f, t, mel)
20 # the Euler step operates in the frequency-domain
21 z_in_f = z_in_f + v_in_f * dt
22 vs.append(v_in_f)
23 # append the straight line velocity
24 vs.append(z_in_f - noise_in_f)
25 # place the subbands to construct a full band spectrogram
26 z_in_f = model.place_subband(z_in_f)
27 # inverse the stft normalization
28 z_in_f = model.stft_normalizer.inverse $( z \_ { \mathrm { - } } \mathrm { i n \_ f } )$
29 # convert the complex spectrogram to waveform
30 z_in_t = torch.istft(z_in_f, **model.stft_kwargs)
31 return z_in_t, vs
```