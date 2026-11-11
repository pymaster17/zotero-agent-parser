#### 6.3.3 Span-prompting baselines

To our knowledge, there are no public separation models supporting span prompting. Therefore we use our text-prompting model as a baseline, comparing span-only and joint text+span conditioning against text-only separation to quantify the benefits of span prompting.

## 7 SAM Audio Results

In this section, we present the main results of SAM AUDIO, covering text, visual, and span prompting, sound removal, model latency, and long-form separation. Detailed ablation studies are deferred to Appendix D.

### 7.1 Text-prompted separation


<table><tr><td rowspan="2">Model</td><td rowspan="2">OSS</td><td rowspan="2">Promptable</td><td colspan="3">General SFX</td><td colspan="3">Speech</td><td colspan="3">Speaker</td><td colspan="3">Music</td><td colspan="3">Instr(wild)</td><td colspan="3">Instr(pro)</td></tr><tr><td>SAJ</td><td>CLAP</td><td>OVR</td><td>SAJ</td><td>CLAP</td><td>OVR</td><td>SAJ</td><td>CLAP</td><td>OVR</td><td>SAJ</td><td>CLAP</td><td>OVR</td><td>SAJ</td><td>CLAP</td><td>OVR</td><td>SAJ</td><td>CLAP</td><td>OVR</td></tr><tr><td>MossFormer2 (Zhao et al., 2024)</td><td>✓</td><td>✗</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>2.43</td><td>0.14</td><td>2.54</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td></tr><tr><td>Tiger (Xu et al., 2024)</td><td>✓</td><td>✗</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>2.47</td><td>0.15</td><td>2.50</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td></tr><tr><td>Fast-GeCo (Wang et al., 2024)</td><td>✓</td><td>✗</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>2.66</td><td>0.16</td><td>2.71</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td></tr><tr><td>Demucs (Défossez, 2023)</td><td>✓</td><td>✗</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>4.48</td><td>0.15</td><td>4.26</td></tr><tr><td>Spleeter (Hennequin et al., 2020)</td><td>✓</td><td>✗</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>4.26</td><td>0.11</td><td>3.90</td></tr><tr><td>FlowSep (Serrà et al., 2024)</td><td>✓</td><td>✓</td><td>2.36</td><td>0.21</td><td>2.65</td><td>2.18</td><td>0.20</td><td>2.14</td><td>1.85</td><td>0.09</td><td>2.13</td><td>2.73</td><td>0.18</td><td>2.90</td><td>2.37</td><td>0.10</td><td>2.69</td><td>2.13</td><td>-0.01</td><td>2.02</td></tr><tr><td>AudioSep (Li et al., 2023)</td><td>✓</td><td>✓</td><td>2.63</td><td>0.25</td><td>2.88</td><td>2.93</td><td>0.28</td><td>2.85</td><td>2.50</td><td>0.17</td><td>2.79</td><td>3.47</td><td>0.27</td><td>3.51</td><td>2.16</td><td>0.13</td><td>2.59</td><td>2.34</td><td>0.04</td><td>2.45</td></tr><tr><td>CLAPSep (Ma et al., 2024)</td><td>✓</td><td>✓</td><td>2.68</td><td>0.23</td><td>2.92</td><td>2.30</td><td>0.22</td><td>2.47</td><td>2.80</td><td>0.17</td><td>2.79</td><td>2.48</td><td>0.04</td><td>2.97</td><td>2.47</td><td>0.14</td><td>2.81</td><td>2.48</td><td>0.04</td><td>2.56</td></tr><tr><td>SoloAudio (Wang et al., 2025)</td><td>✓</td><td>✓</td><td>3.29</td><td>0.25</td><td>2.97</td><td>3.45</td><td>0.30</td><td>3.32</td><td>2.26</td><td>0.19</td><td>2.45</td><td>2.68</td><td>0.21</td><td>2.47</td><td>2.92</td><td>0.13</td><td>2.71</td><td>2.65</td><td>0.01</td><td>2.30</td></tr><tr><td>AudioShake (Audioshake, 2025)</td><td>✗</td><td>✗</td><td>-</td><td>-</td><td>-</td><td>3.90</td><td>0.28</td><td>3.95</td><td>3.28</td><td>0.14</td><td>3.51</td><td>3.22</td><td>0.29</td><td>3.37</td><td>3.37</td><td>0.29</td><td>3.43</td><td>3.87</td><td>0.29</td><td>4.28</td></tr><tr><td>MoisesAI (Moises.AI, 2025)</td><td>✗</td><td>✗</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>3.79</td><td>0.27</td><td>3.90</td><td>3.03</td><td>0.29</td><td>3.12</td><td>3.78</td><td>0.28</td><td>4.22</td></tr><tr><td>FADR (FADR, 2025)</td><td>✗</td><td>✗</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>2.44</td><td>0.19</td><td>2.45</td><td>3.63</td><td>0.25</td><td>3.92</td></tr><tr><td>LalalAI (Lalal.AI, 2025)</td><td>✗</td><td>✗</td><td>-</td><td>-</td><td>-</td><td>3.77</td><td>0.33</td><td>3.92</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>3.07</td><td>0.25</td><td>3.03</td><td>3.83</td><td>0.27</td><td>4.18</td></tr><tr><td>Auphonic (Auphonic, 2025)</td><td>✗</td><td>✗</td><td>-</td><td>-</td><td>-</td><td>4.32</td><td>0.27</td><td>4.08</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td></tr><tr><td>ElevenLabs (ElevenLabs, 2025)</td><td>✗</td><td>✗</td><td>-</td><td>-</td><td>-</td><td>3.79</td><td>0.25</td><td>3.72</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td></tr><tr><td>SAM AUDIO</td><td>✓</td><td>✓</td><td>4.35</td><td>0.31</td><td>3.59</td><td>4.67</td><td>0.35</td><td>4.29</td><td>4.51</td><td>0.18</td><td>4.15</td><td>4.45</td><td>0.26</td><td>4.05</td><td>4.32</td><td>0.31</td><td>4.00</td><td>4.82</td><td>0.28</td><td>4.45</td></tr></table>

Table 10 Comparison against text-prompted baselines. —: not applicable. OVR: overall subjective score.


![](paddle-vl-1.6_images/img_in_chart_box_153_822_445_1065.jpg)


![](paddle-vl-1.6_images/img_in_chart_box_445_824_757_1059.jpg)


![](paddle-vl-1.6_images/img_in_chart_box_756_825_1070_1063.jpg)


![](paddle-vl-1.6_images/img_in_chart_box_144_1074_452_1292.jpg)


![](paddle-vl-1.6_images/img_in_chart_box_453_1067_760_1290.jpg)


![](paddle-vl-1.6_images/img_in_chart_box_761_1072_1077_1290.jpg)


Figure 7 Net Win Rate (%) of SAM AUDIO against SoTA separation models in text-prompted tasks. †: proprietary models


Table 10 presents quantitative comparisons between SAM Audio and a range of public text-prompted separation models. The baselines fall into two broad categories: general models that aim to handle a wide variety of separation tasks (such as AudioSep, FlowSep, SoloAudio, and CLAPSep), and specialized models
