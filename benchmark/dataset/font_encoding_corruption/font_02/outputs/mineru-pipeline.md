ticks\_per\_beat=220, format 1, 3 tracks   
track 0:   
dt=0 set\_tempo500000 us/beat   
dt= 0 time\_signature 4/4   
dt= 1 end\_of\_track   
track 1: (= trk 0 in the table above)   
dt= 0 program\_change ch=0 program=0   
dt= 0 note\_on ch=0 note=51 vel=78   
dt= 0 note\_on ch=0 note=58 vel=78   
dt= 0 note\_on ch=0 note=63 vel=78   
dt= 0 note\_on ch=0 note=67 vel=78   
dt=220 note\_on ch=0 note=51 vel=0   
dt= 0 note\_on ch=0 note=53 vel=78   
dt= 0 note\_on ch=0 note=58 vel=0   
dt= 0 note\_on ch=0 note=63 vel=0   
dt= 0 note\_on ch=0 note=67 vel=0   
dt=220 note\_on ch=0 note=53 vel=0   
dt= 1 end\_of\_track   
track 2: (= trk 1 in the table above)   
dt= 0 program\_change ch=1 program=41   
dt= 0 note\_on ch=1 note=55 vel=78   
dt=220 note\_on ch=1 note=55 vel=0   
dt= 1 end\_of\_track

Table 5: The same notes as MIDI events. Every event the file holds, meta track included. Note-off is a note\_on of velocity zero, and dt is a delta time in ticks, so seconds follow only from ticks\_per\_beat together with set\_tempo.

Two properties of this format drive the design. Timing is in ticks against a ticks\_per\_beat grid plus a tempo map, so an absolute onset in seconds is only recoverable by integrating tempo changes; and note-off is a separate event, so duration must be reconstructed by pairing. PMT stores an absolute 10 ms shift and an explicit duration instead, which is what makes the stream tempo-free and invertible without pairing.

The tokens. Encoding those 6 notes gives 27 tokens (4.50 per note including the two sentinels):

<BOS> TRACK\_0 PROG\_0 PITCH\_51 DURP\_49 VEL\_19   
PITCH\_58 DURP\_49VEL\_19 PITCH\_63 DURP\_49   
VEL\_19PITCH\_67 DURP\_49 VEL\_19 TRACK\_1   
PROG\_41 PITCH\_55 DURP\_49 VEL\_19 TSHIFT\_49   
TRACK\_0 PROG\_0 PITCH\_53 DURP\_49 VEL\_19 <EOS>

Reading it. <BOS> opens and <EOS> closes the stream. Notes are emitted in (onset, track, pitch) order, and each contributes PITCH → DURP →VEL, preceded by a TSHIFT when the onset advances and by a (TRACK, PROG) pair when the instrument changes. Both are omitted otherwise, which is the economy of the scheme: the four notes of the opening chord share one onset, so three of them cost three tokens each and no timing token at all, and a passage that stays on one instrument pays for its program once.

Indices count units, starting at one. TSHIFTk is a gap of (k+1)τ and DURPk a duration of (k+1)τ with τ=10 ms, since a zero-length shift or note is never emitted; the 0.50 s gap and the 0.50 s durations above therefore appear as TSHIFT\_49 and DURP\_49. A gap longer than one token spans (100τ=1 s) is tiled by repeated maximal shifts. VELk is one of 32 bins over the MIDI 0–127 range, so velocity 78 lands in bin 19.

The four special symbols are <PAD>, <BOS>, <EOS> and <BAR>. <BAR> belongs to the beat-grid mode and is unused in the performance-timed mode reported throughout the paper, which is why no bar marker appears here. Total music vocabulary: 609 symbols.

Four encoder rules, located in real generations. The example above shows a chord and one onset advance. These four cases were found by scanning generated files for a window that actually exhibits each behaviour and then encoding that window, so the strings below are emitted by the encoder:

Long gap, tiled TRACK\_0 PROG\_0 PITCH\_67 DURP\_41 VEL\_17   
the 1.52 s gap needs TSHIFT\_99 TSHIFT\_51 PITCH\_55 DURP\_199   
two tokens: one maximal VEL\_11 PITCH\_67 DURP\_199 VEL\_13   
TSHIFT\_99 (1 s) plus TSHIFT\_0 PITCH\_60 DURP\_199 VEL\_11   
the remainder   
Drum track TRACK\_0 PROG\_48 PITCH\_83 DURP\_10 VEL\_21   
a drum track is carried by TSHIFT\_0 TRACK\_1 PROG\_128 PITCH\_39   
PROG\_128, outside the DURP\_1 VEL\_26 TSHIFT\_28 TRACK\_2 PROG\_0   
0–127 GM range PITCH\_31 DURP\_49 VEL\_25 PITCH\_57   
DURP\_17VEL\_20   
Instrument change TRACK\_0 PROG\_0 PITCH\_64 DURP\_13 VEL\_12   
each change of instru- TRACK\_1 PROG\_40 PITCH\_69 DURP\_13   
ment re-emits (TRACK, VEL\_12 PITCH\_73 DURP\_13 VEL\_12 PITCH\_76   
PROG) ; notes in between DURP\_13 VEL\_12   
do not   
Velocity range TRACK\_0 PROG\_0 PITCH\_67 DURP\_50 VEL\_17   
velocities 62, 66, 70 land TSHIFT\_0 PITCH\_63 DURP\_49 VEL\_16   
in distinct VEL bins, so PITCH\_72 DURP\_49 VEL\_17 TSHIFT\_0   
dynamics survive the en- PITCH 48 DURP 48VEL 15   
coding  
Table 6: Four encoder rules, each located in a real generation. The token strings are emitted by the shipped encoder on the window named in the left column.

The round trip. Decoding those tokens returns 6 notes with pitch and velocity exact, maximum onset error 0.0 ms and maximum duration error 0.0 ms, both within the τ/2=5 ms bound of Proposition 1.

## B.3 Paired Data Samples: MIDI, Tokens, Score

Four generations shown as the three artefacts that must agree: the events a MIDI file actually stores, the token stream the shipped tokenizer emits for them, and the same notes engraved. Excerpts are short so the stream fits on the page and can be checked symbol by symbol; the score is engraved from the identical excerpt, so the three views cannot drift apart. Section conventions (index bases, omission rules, special symbols) are stated once in Appendix B.2 and not repeated per example.

Example A05-1. Chosen for a chord and one onset advance: three of the four chord tones cost no timing token. Instruments: track 0: Acoustic Grand Piano (PROG\_0), track 1: Viola (PROG\_41).

Caption.

A bright and yearning film-score cue for piano, strings and soft synth pad, with a rising chord progression