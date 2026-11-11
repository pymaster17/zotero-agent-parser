```txt
ticks_per_beat=220, format 1, 3 tracks
track 0:
dt= 0 set_tempo 500000 us/beat
dt= 0 time_signature 4/4
dt= 1 end_of_track
track 1: (= trk 0 in the table above)
dt= 0 program_change ch=0 program=0
dt= 0 note_on ch=0 note=51 vel=78
dt= 0 note_on ch=0 note=58 vel=78
dt= 0 note_on ch=0 note=63 vel=78
dt= 0 note_on ch=0 note=67 vel=78
dt=220 note_on ch=0 note=51 vel=0
dt= 0 note_on ch=0 note=53 vel=78
dt= 0 note_on ch=0 note=58 vel=0
dt= 0 note_on ch=0 note=63 vel=0
dt= 0 note_on ch=0 note=67 vel=0
dt=220 note_on ch=0 note=53 vel=0
dt= 1 end_of_track
track 2: (= trk 1 in the table above)
dt= 0 program_change ch=1 program=41
dt= 0 note_on ch=1 note=55 vel=78
dt=220 note_on ch=1 note=55 vel=0
dt= 1 end_of_track
```

Table 5: The same notes as MIDI events. Every event the file holds, meta track included. Note-off is a note\_on of velocity zero, and dt is a delta time in ticks, so seconds follow only from ticks\_per\_beat together with set\_tempo.

Two properties of this format drive the design. Timing is in ticks against a ticks\_per\_beat grid plus a tempo map, so an absolute onset in seconds is only recoverable by integrating tempo changes; and note-off is a separate event, so duration must be reconstructed by pairing. PMT stores an absolute 10 ms shift and an explicit duration instead, which is what makes the stream tempo-free and invertible without pairing.

The tokens. Encoding those 6 notes gives 27 tokens (4.50 per note including the two sentinels):

```txt
<BOS> TRACK_0 PROG_0 PITCH_51 DURP_49 VEL_19
PITCH_58 DURP_49 VEL_19 PITCH_63 DURP_49
VEL_19 PITCH_67 DURP_49 VEL_19 TRACK_1
PROG_41 PITCH_55 DURP_49 VEL_19 TSHIFT_49
TRACK_0 PROG_0 PITCH_53 DURP_49 VEL_19 <EOS>
```

Reading it. <BOS> opens and <EOS> closes the stream. Notes are emitted in (onset, track, pitch) order, and each contributes PITCH→DURP→VEL, preceded by a TSHIFT when the onset advances and by a (TRACK, PROG) pair when the instrument changes. Both are omitted otherwise, which is the economy of the scheme: the four notes of the opening chord share one onset, so three of them cost three tokens each and no timing token at all, and a passage that stays on one instrument pays for its program once.

Indices count units, starting at one. TSHIFT $_{k}$ is a gap of $(k+1)\tau$ and DURP $_{k}$ a duration of $(k+1)\tau$ with $\tau=10ms$ , since a zero-length shift or note is never emitted; the 0.50 s gap and the 0.50 s durations above therefore appear as TSHIFT\_49 and DURP\_49. A gap longer than one token spans $(100\tau=1s)$ is tiled by repeated maximal shifts. VEL $_{k}$ is one of 32 bins over the MIDI 0–127 range, so velocity 78 lands in bin 19.

The four special symbols are <PAD>, <BOS>, <EOS> and <BAR>. <BAR> belongs to the beat-grid mode and is unused in the performance-timed mode reported throughout the paper, which is why no bar marker appears here. Total music vocabulary: 609 symbols.

Four encoder rules, located in real generations. The example above shows a chord and one onset advance. These four cases were found by scanning generated files for a window that actually exhibits each behaviour and then encoding that window, so the strings below are emitted by the encoder:

```txt
Long gap, tiled
    the 1.52 s gap needs
    two tokens: one maximal
    TSHIFT_99 (1 s) plus
    the remainder

Drum track
    a drum track is carried by
    PROG_128, outside the
    0–127 GM range

Instrument change
    each change of instrument re-emits (TRACK,
    PROG); notes in between
    do not

Velocity range
    velocities 62, 66, 70 land
    in distinct VEL bins, so
    dynamics survive the encoding

TRACK_0 PROG_0 PITCH_67 DURP_41 VEL_17
TSHIFT_99 TSHIFT_51 PITCH_55 DURP_199
VEL_11 PITCH_67 DURP_199 VEL_13
TSHIFT_0 PITCH_60 DURP_199 VEL_11

TRACK_0 PROG_48 PITCH_83 DURP_10 VEL_21
TSHIFT_0 TRACK_1 PROG_128 PITCH_39
DURP_1 VEL_26 TSHIFT_28 TRACK_2 PROG_0
PITCH_31 DURP_49 VEL_25 PITCH_57
DURP_17 VEL_20

TRACK_0 PROG_0 PITCH_64 DURP_13 VEL_12
TRACK_1 PROG_40 PITCH_69 DURP_13
VEL_12 PITCH_73 DURP_13 VEL_12 PITCH_76
DURP_13 VEL_12

TRACK_0 PROG_0 PITCH_67 DURP_50 VEL_17
TSHIFT_0 PITCH_63 DURP_49 VEL_16
PITCH_72 DURP_49 VEL_17 TSHIFT_0
PITCH_48 DURP_48 VEL_15
```  
Table 6: Four encoder rules, each located in a real generation. The token strings are emitted by the shipped encoder on the window named in the left column.

The round trip. Decoding those tokens returns 6 notes with pitch and velocity exact, maximum onset error 0.0 ms and maximum duration error 0.0 ms, both within the $\tau/2=5$ ms bound of Proposition 1.

## B.3 Paired Data Samples: MIDI, Tokens, Score

Four generations shown as the three artefacts that must agree: the events a MIDI file actually stores, the token stream the shipped tokenizer emits for them, and the same notes engraved. Excerpts are short so the stream fits on the page and can be checked symbol by symbol; the score is engraved from the identical excerpt, so the three views cannot drift apart. Section conventions (index bases, omission rules, special symbols) are stated once in Appendix B.2 and not repeated per example.

Example A05-1. Chosen for a chord and one onset advance: three of the four chord tones cost no timing token. Instruments: track 0: Acoustic Grand Piano (PROG\_0), track 1: Viola (PROG\_41).

Caption.

A bright and yearning film-score cue for piano, strings and soft synth pad, with a rising chord progression