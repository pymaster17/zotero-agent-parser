ticks_per_beat=220,format 1,3tracks track 0:dt=0 set_tempo 500000 us/beat dt=0time_signature 4/4dt= 1 end of track track 1: (= trk 0 in the table above)dt= 0 program change ch=0 proqram=0dt= 0 note on ch=0 note=51 vel=78dt= 0 note on ch=0 note=58 vel=78dt= 0note on ch=0 note=63 vel=78dt= 0note_on ch=0 note=67 vel=78dt=220 note_on ch=0 note=51 vel=0dt=0note on ch=0 note=53 yel=78dt=0note on ch=0 note=58 yel=0dt= 0 note on ch=0 note=63 vel=0dt=0note_on ch=0 note=67 vel=0dt=220note_on ch=0 note=53 vel=0dt= 1 end of track track 2: (= trk 1 in the table above)dt= 0 program_change ch=1 proqram=41dt= 0note_on ch=1 note=55 vel=78dt=220 note_on ch=1 note=55 vel=0dt= 1 end of track 

Table 5: The same notes as MIDI events. Every event the file holds, meta track included. Note-of is a note_on of velocity zero, and dt is a delta time in ticks, so seconds follow only from ticks_per_beat together with set_tempo.


Two properties of this format drive the design. Timing is in ticks against a ticks_per_beat grid plus a tempo map, so an absolute onset in seconds is only recoverable by integrating tempo changes; and note-off is a separate event,so duration must be reconstructed by pairing. PMT stores an absolute 10 ms shift and an explicit duration instead, which is what makes the stream tempo-free and invertible without pairing.



The tokens. Encoding those 6 notes gives 27 tokens (4.50per note including the two sentinels):

<BOS>TRACK_0 PROG_0PITCH_51DURP_49VEL_19PITCH 58DURP 49VEL 19PITCH 63DURP49VEL 19PITCH 67DURP 49VEL 19TRACK1PROG 41PITCH 55DURP 49VEL 19 TSHIFT49TRACK_0 PROG_0PITCH_53DURP_49 VEL_19 <EOS>

Reading it. <BOS> opens and <EOS> closes the stream.Notes are emitted in (onset, track, pitch) order, and each contributes PITCH →DURP →VEL, preceded by a TSHIFT when the onset advances and by a (TRACK, PROG)  pair when the instrument changes. Both are omitted otherwise.which is the economy of the scheme: the four notes of the opening chord share one onset, so three of them cost three tokens each and no timing token at all, and a passage that stays on one instrument pays for its program once.

Indices count units, starting at one. TSHIFTk is a gap of $(k{+}1)\tau$and DURPkaduration of (k+1)τ with$\tau{=}10$ms,since a zero-length shift or note is never emitted; the 0.50 s gap and the 0.50s durations above therefore appear as TSHIFT_49 and DURP_49.A gap longer than one token spans$(100\tau{=}1\mathrm{s})$ is tiled by repeated maximal shifts. VELk is one of 32 bins over the MIDI 0–127 range, so velocity 78lands in bin 19.



The four special symbols are <PAD>,<BOS>,<EOS>and <BAR>.<BAR> belongs to the beat-grid mode and is unused in the performance-timed mode reported throughout the paper, which is why no bar marker appears here. Total music vocabulary: 609 symbols.



Four encoder rules, located in real generations. The example above shows a chord and one onset advance. These four cases were found by scanning generated files for a window that actually exhibits each behaviour and then encoding that window, so the strings below are emitted by the encoder:


<html><body><table><tr><td>Long gap, tiled the 1.52s gap needs two tokens: one maximal VEL_11 PROG_128,outsidethe</td><td>TRACK 0 PROG 0 PITCH 67 DURP 41 VEL17 TSHIFT 99 TSHIFT 51 PITCH 55 DURP 199 PITCH_67 DURP_199 VEL_13 TSHIFT_0PITCH_60DURP_199 VEL_11</td></tr><tr><td>TSHIFT_99 (1s)plus the remainder Drum track a drum track is carried by DURP1VEL26TSHIFT_28 TRACK_2PROG_0</td><td>TRACK 0 PROG 48 PITCH 83 DURP10VEL21 TSHIFT_O TRACK_1 PROG_128PITCH_39</td></tr><tr><td>0–127 GM range DURP 17 VEL 20 Instrument change each change of instru- TRACK_1 ment re-emits (TRACK, PROG);notes in between DURP_13 VEL12 do not</td><td>PITCH_31DURP_49 VEL_25PITCH_57 TRACK 0 PROG 0PITCH 64 DURP 13 VEL12 PROG_40 PITCH_69 DURP_13 VEL 12 PITCH 73 DURP 13 VEL 12 PITCH 76</td></tr><tr><td>Velocity range velocities 62, 66, 70 land TSHIFT_O in distinct VEL bins, so PITCH 72 dynamics survive the en-</td><td>TRACK 0 PROG 0PITCH 67 DURP 50 VEL17 PITCH 63 DURP_49 VEL_16 DURP 49 VEL_17 TSHIFTO</td></tr><tr><td>coding</td><td>PITCH48 DURP48 VEL15</td></tr></table></body></html>


Table 6: Four encoder rules, each located in a real generation. The token strings are emitted by the shipped encoder on the window named in the left column. 


The round trip. Decoding those tokens returns 6 notes with pitch and velocity exact, maximum onset error 0.0 ms and maximum duration error 0.0ms, both within the $\tau/2{=}5$ i ms bound of Proposition 1.



### B.3 Paired Data Samples: MIDI, Tokens, Score 

Four generations shown as the three artefacts that must agree:the events a MIDI file actually stores, the token stream the shipped tokenizer emits for them, and the same notes engraved. Excerpts are short so the stream fits on the page and can be checked symbol by symbol; the score is engraved from the identical excerpt, so the three views cannot drift apart.Section conventions (index bases, omission rules, special symbols) are stated once in Appendix B.2 and not repeated per example.



Example A05-1. Chosen for a chord and one onset advance: three of the four chord tones cost no timing token.Instruments: track 0: Acoustic Grand Piano (PROG_0), track 1: Viola (PROG_41).



Caption.

A bright and yearning film-score cue for piano, strings and soft synth pad, with a rising chord progression
