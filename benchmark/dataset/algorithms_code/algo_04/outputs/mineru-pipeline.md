PRODUCTION QUERY: "niche Icelandic post-punk"   
Round 1 plan   
1 retrieval dispatched:   
[1] tag search region=Iceland, genre=post-punk   
EXECUTE returned 3 candidates.   
REFLECT (Round 1)   
candidates returned : 3   
sufficient : no   
diagnosis : "Geography and genre constraints   
are simultaneously over-tight."   
hint : "Relax geography to Nordic; expand   
genre to post-punk + alternative   
rock; add a semantic-recall path   
covering'cold Icelandic atmosphere'."   
next action: retry\_relaxed   
Round 2 plan (revised per hint)   
3 parallel retrievals dispatched:   
[1] tag search region=Nordic,genre=post-punk   
[2] tag search region=Nordic,genre=alt-rock   
[3] semantic recall "cold Icelandic atmosphere"   
REFLECT → proceed. Returned a 15-track playlist.  
Figure 4: A reflective-retry trace from production.

server-sent events, so the user starts seeing the response while ranking and explanation generation are still running.

## 3 Experiments

## 3.1 Setup

We evaluate Melo along three axes: production impact, failurespecific effectiveness, and operational cost. Production impact is measured by a one-month online A/B test across NetEase Cloud Music's playlist surfaces: the treatment arm sees a Muse Mix entry alongside the existing playlist surfaces, and the control arm sees only the existing surfaces. Failure-specific effectiveness is measured by two targeted analyses on an evaluation set (described next): a layer-wise ablation of the entity-grounding stack and a triggeredsession analysis of reflective retry. Each analysis is run three times with Kimi K2.5 [7] as the backbone LLM at temperature 0.3 to surface LLM non-determinism, and we report mean ± one standard deviation. Additional evaluations with DeepSeek-V4-Flash yielded consistent directional conclusions; the production system runs a multi-model configuration for operational stability. Operational cost is measured by node-level latency and incremental overhead introduced by verification and retry.

Evaluation set. We construct an internal evaluation set of 298 queries by stratified sampling from a large corpus of real typing queries on NetEase Cloud Music, organized by query type and supplemented with a few templated probes for failure patterns whose natural production frequency is too low to yield a stable signal. Because it deliberately over-samples the two failure modes this paper targets (entity ambiguity and long-tail/complex requests), the set is a targeted stress test rather than a traffic-proportional sample; rates measured on it (e.g., the 5.8% retry-trigger rate) are properties of this set, not estimates of raw production frequency.

Table 1: Online A/B test on NetEase Cloud Music's playlist surfaces; values are conservative lower bounds (>X).
<table><tr><td>Metric</td><td>Reported impact</td></tr><tr><td>Primary playlist retention metric</td><td>&gt;2pp</td></tr><tr><td>Core playlist engagement metric</td><td>&gt;1min</td></tr></table>

The set is stratified into three classes, each tied to a specific analysis below:

• Entity-ambiguity queries (\~35%): title-artist homonyms, “A's B” constructions, verb-prefix commands such as “play X”, negation patterns, alias or nickname references, and artist queries phrased like tag queries. Primary target of the entitygrounding ablation.

• Long-tail or complex queries (\~40%): multi-constraint cross, complex negation, niche artists, cross-era or cross-genre composites, abstract emotion or scene, lyric-content retrieval, and mixed precise-plus-fuzzy intents. Primary driver of retry triggers in the reflective-retry analysis.

• Regular baseline queries (\~25%): exact title or artist lookup, tag and emotion recommendation, and history-based personalization. The no-failure-mode floor for both analyses and the dominant pool of non-retry sessions used in the latency report.

Every query carries a design intent and reference annotations along four dimensions—entity correctness, retry behavior, failure mode, and result quality—produced under a unified annotation guideline. Each query is replayed three times under each configuration with backbone LLM temperature 0.3 to surface stochasticity, and the per-configuration measurement volume is on the order of 10³. The set is small relative to the platform's live traffic and covers Chinese music-platform queries only; larger, cross-market evaluation remains future work.

## 3.2 Online A/B Test

Table 1 reports the online A/B result. We compared two randomized arms across NetEase Cloud Music's playlist surfaces from April 2 to May 10, covering approximately one million users with equal traffic allocation between arms: a treatment arm in which users have access to Muse Mix as an additional playlist surface alongside the existing playlist products, and a control arm in which users have only the existing surfaces. Two surface-level metrics moved in the treatment arm. A primary playlist retention metric which is defined in Table 1 rose by over 2 percentage points. A core playlist engagement metric, also aggregated across all playlist surfaces, rose by over one minute. We read the two surface-level lifts together as consistent with expansion rather than cannibalization: a Muse Mix-internal lift would have been the natural prediction, while a lift across all playlist surfaces means the new surface attracts behavior that the existing surfaces were not capturing. Because Muse Mix is a product surface, this experiment measures the value of the deployed system as a whole: Melo exists to power Muse Mix and cannot be stripped of its product shell for an isolated online test. The two mechanism-level contributions are therefore evaluated separately and offline—the layer-wise entity-grounding