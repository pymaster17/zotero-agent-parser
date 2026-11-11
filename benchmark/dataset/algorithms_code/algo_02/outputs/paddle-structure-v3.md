Algorithm 2 Simplified Sampling Algorithm (Xt in Frequency Domain)

Require:
1: nn_model: pre-trained neural network model 
2:C: conditional input 

Ensure:
4: Generated audio waveform wave 

5:
6: X0 ∼N(0, 1)[d,F] //Initialize with Gaussian noise 
7: Xf ← X0

8:
9: fori ←0 to N −1do 

10: dt ← ti+1 −ti ∥ Calculate step interval 

11:vf ← nn_model.predict(Xf, ti, C)

12:X ← X f + vf · dt /Euler step 

13: end for 

14:
15: X1 ← X f 

16: wave ←ISTFT(X1)

17:
18: return wave 

## Detailed Algorithm 2: Sample Frequency Domain 

1def sample_freq_domain(model,mel,ts):
2111

3:param model: A pre-trained frequency-domain RFWave model.
4:param mel: A batch of mel-spectrogram data, [batch_size, channels 
, num_frames].

5:param ts: The selected sampling time points.

6:return: The reconstructed audio waveform, [batch_size, num_frames 
* hop_Iength] .

7111

8batch_size, num_frames = mel.shape[0], mel.shape[2]
6t msasrs 
OI  s stops pom = s ur so 
1aec.reeeeererereaeeaeerrm 
12

13z_in_f=noise_in_f 

14vs = [] # used for selecting sampling time points 
15for i in range(len(ts) - 1):
16t = ts[i]

17dt = ts[i + 1] - ts[i ]

18# the model runs at frame-level feature.

19v_in_f=model.predict(z_in_f,t,mel)

20# the Euler step operates in the frequency-domain 
21z_in_f = z_in_f + v_in_f * dt 
22vs.append(v_in_f)

23## append the straight line velocity 
24vs.append(z_in_f - noise_in_f)

25# place the subbands to construct a full band spectrogram 
26z_in_f=model.place_subband(z_in_f)

27# inverse the stft normalization 
28z_in_f= model.stft_normalizer.inverse(z_in_f)
29# convert the complex spectrogram to waveform 
30z_in_t =torch.istft(z_in_f,**model.stft_kwargs)
31return z_in_t,vs
