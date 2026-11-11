Algorithm 2 Simplified Sampling Algorithm ($X_t$ in Frequency Domain)

Require:
1: nn_model: pre-trained neural network model
2: $C$: conditional input
3: $\{t_i\}_{i=0}^N$: time steps where $0 = t_0 < t_1 < \ldots < t_N = 1$

Ensure:
4: Generated audio waveform wave
5:
6: $X_0 \sim \mathcal{N}(0, 1)^{[d, F]}$ // Initialize with Gaussian noise
7: $X_t^\mathrm{f} \leftarrow X_0$
8:
9: for $i \leftarrow 0$to$N - 1$ do
10:    $dt \leftarrow t_{i+1} - t_i$ // Calculate step interval
11:    $v_t^\mathrm{f} \leftarrow nn\_model.predict(X_t^\mathrm{f}, t_i, C)$
12:    $X_t^\mathrm{f} \leftarrow X_t^\mathrm{f} + v_t^\mathrm{f} \cdot dt$ // Euler step
13: end for
14:
15: $X_1 \leftarrow X_t^\mathrm{f}$
16: wave \leftarrow ISTFT($X_1$)
17:
18: return wave

## Detailed Algorithm 2: Sample Frequency Domain

def sample_freq_domain(model, mel, ts):
    ...
    :param model: A pre-trained frequency-domain RFWave model.
    :param mel: A batch of mel-spectrogram data, [batch_size, channels, num_frames].
    :param ts: The selected sampling time points.
    :return: The reconstructed audio waveform, [batch_size, num_frames * hop_length].
    ...
    batch_size, num_frames = mel.shape[0], mel.shape[2]
    noise_in_f = torch.randn([batch_size, model.n_fft + 2, num_frames])
    noise_in_f = model.get_subband(noise_in_f)
    mel = torch.repeat_interleave(mel, model.num_bands, 0)

    z_in_f = noise_in_f
    vs = []  # used for selecting sampling time points
    for i in range(len(ts) - 1):
        t = ts[i]
        dt = ts[i + 1] - ts[i]
        # the model runs at frame-level feature.
        v_in_f = model.predict(z_in_f, t, mel)
        # the Euler step operates in the frequency-domain
        z_in_f = z_in_f + v_in_f * dt
        vs.append(v_in_f)
    # append the straight line velocity
    vs.append(z_in_f - noise_in_f)
    # place the subbands to construct a full band spectrogram
    z_in_f = model.place_subband(z_in_f)
    # inverse the stft normalization
    z_in_f = model.stft_normalizer.inverse(z_in_f)
    # convert the complex spectrogram to waveform
    z_in_t = torch.istft(z_in_f, **model.stft_kwargs)
    return z_in_t, vs
