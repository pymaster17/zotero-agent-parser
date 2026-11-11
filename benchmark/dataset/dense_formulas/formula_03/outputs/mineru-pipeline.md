## III. THE MODEL

DiaPer shares many facets with other EEND models, such as defining diarization as a per-speaker-per-time-frame binary classification problem. Given a sequence of observations (features) $\mathbf { X } \in \mathbb { R } ^ { \bar { T } \times F }$ where $T$ denotes the sequence length and F the feature dimensionality, the model produces $\hat { \mathbf { Y } } \in \overline { { ( 0 , 1 ) } } ^ { T \times S }$ which represent the speech activity probabilities of the S speakers for each time-frame. Just like with EEND-EDA, the model is trained so that Y matches to the reference labels $\mathbf { Y } \in \{ 0 , 1 \} ^ { T \times S }$ where $y _ { t , s } = 1$ if speaker s is active at time t and silent otherwise. The main difference between EEND-EDA and DiaPer is in how the attractors are obtained given the frame embeddings. As shown in Figure 1, DiaPer makes use of Perceivers to obtain the attractors instead of the LSTMbased encoder-decoder.

The main two modules in DiaPer are the frame encoder and the attractor decoder. As shown in Figure 2 and proposed in [13], the frame encoder receives the sequence of frame features X and transforms them with a few chained selfattention layers $\mathbf { E } = F$ rameEncoder(X) to obtain the frame embeddings $\mathbf { E } \in \mathbb { R } ^ { T \times D }$ . The attractor decoder receives the frame embeddings and produces attractors $\mathbf { A } = P e r c D e c ( \mathbf { E } )$ with $\mathbf { A } \in \mathbb { R } ^ { A \times D \bar { 1 } }$ which are in turn compared with the frame embeddings to determine which speaker is active at each timeframe: $\hat { \mathbf Y } = \sigma ( \mathbf E P e r c D e c ( \mathbf E ) ^ { \top } )$ 1

In other words, the frame encoder is in charge of transforming the initial input features into deeper and more contextualized representations from which (a) the attractors will be estimated, and (b) the frame-wise activation of each speaker will be determined. Several encoder layers are used to extract such representations and, in a similar way as presented in [27], each layer also includes frame-speaker activities conditioning. As shown in Figure 2, intermediate attractors are calculated given the frame embeddings of each frame encoder layer. The intermediate attractors are then weighted by intermediate frame activities and transformed into the frame embedding space to produce the conditioning. While in EEND-EDA the input frame embeddings are directly processed to obtain attractors, attractors obtained with an attention mechanism need queries to be compatible with keys. The intermediate loss ensures that they match at different encoder layers, thus easing the compatibility at the end of the frame encoder. The attractors are always calculated with the same Perceiver-based decoder, i.e. the parameters are shared for all the intermediate attractors.

More formally, the FrameEncoder consists of

$$
{ \bf e } _ { t } ^ { ( 0 ) } = { \bf W } _ { i n } { \bf x } _ { t } + { \bf b } _ { i n }
$$

$$
\mathbf { E } ^ { ( 0 ) } = [ \mathbf { e } _ { 1 } ^ { ( 0 ) } , \dots , \mathbf { e } _ { T } ^ { ( 0 ) } ]\tag{1}
$$

(2)

$$
\mathbf { E } ^ { ( l ) } = F r E n c L a y e r _ { l } ( \mathbf { E } ^ { ( l - 1 ) } + C o n d i t i o n ( \mathbf { E } ^ { ( l - 1 ) } ) )\tag{3}
$$

where $1 \ \leq \ l \ \leq \ L$ and L is the number of self-attention layers (FrEncLayerl denoting the ${ { l } ^ { t h } }$ self-attention layer)

and ${ \bf W } _ { i n } \in \mathbb { R } ^ { D \times F }$ and $\mathbf { b } _ { i n } \in \mathbb { R } ^ { D }$ are the weights and biases of the input transformation on the frames.

$$
\bar { \mathbf { E } } ^ { ( l - 1 ) } = L N ( \mathbf { E } ^ { ( l - 1 ) } )\tag{4}
$$

$$
\hat { \mathbf { E } } ^ { ( l - 1 ) } = L N ( \bar { \mathbf { E } } ^ { ( l - 1 ) } + M H S A ^ { ( l ) } ( \bar { \mathbf { E } } ^ { ( l - 1 ) } ) )\tag{5}
$$

$$
F F ( \hat { \mathbf { E } } ^ { ( l - 1 ) } ) = R e L U ( \hat { \mathbf { E } } ^ { ( l - 1 ) } \mathbf { W } _ { 1 } ^ { ( l ) } + \mathbf { 1 } \mathbf { b } _ { 1 } ^ { ( l ) \top } ) \mathbf { W } _ { 2 } ^ { ( l ) } + \mathbf { 1 } \mathbf { b } _ { 2 } ^ { ( l ) \top }\tag{6}
$$

$$
\mathbf { C } _ { h } ^ { ( l ) } = S o f t m a x \Big ( \frac { \bar { \mathbf { E } } ^ { ( l - 1 ) } \mathbf { Q } _ { h } ^ { ( l ) } ( \bar { \mathbf { E } } ^ { ( l - 1 ) } \mathbf { K } _ { h } ^ { ( l ) } ) ^ { \top } } { \sqrt { d } } \Big ) ( \bar { \mathbf { E } } ^ { ( l - 1 ) } \mathbf { V } _ { h } ^ { ( l ) } )\tag{7}
$$

$$
M H S A ^ { ( l ) } ( \bar { \mathbf { E } } ^ { ( l - 1 ) } ) = [ \mathbf { C } _ { 1 } ^ { ( l ) } \cdot \mathbf { \mu } . . . \mathbf { C } _ { H } ^ { ( l ) } ] \mathbf { O } ^ { ( l ) }\tag{8}
$$

$$
F r E n c L a y e r ( \mathbf { E } ^ { ( l - 1 ) } ) = \hat { \mathbf { E } } ^ { ( l - 1 ) } + F F ( \hat { \mathbf { E } } ^ { ( l - 1 ) } )\tag{9}
$$

where H is the number of heads (with $1 \leq h \leq H )$ ${ \bf W } _ { 1 } \in  { }$ $\mathbb { R } ^ { D \times D _ { f f } }$ $\mathbf { W } _ { 2 } \in \mathbb { R } ^ { D _ { f f } \times D } , \mathbf { b } _ { 1 } \in \mathbb { R } ^ { D _ { f f } } , \mathbf { b } _ { 2 } \in \mathbb { R } ^ { D }$ are the weights and biases of the position-wise feed-forward layer, $\mathbf { 1 } \in \mathbb { R } ^ { T }$ is an all-one vector, $R e L U ( \cdot )$ is the rectified linear unit activation function, $\mathbf { Q } _ { h } ^ { ( l ) } \in \mathbb { R } ^ { D \times d } , \mathbf { K } _ { h } ^ { ( l ) } \in \mathbb { R } ^ { D \times d } , \mathbf { V } _ { h } ^ { ( l ) } \in$ $\mathbb { R } ^ { D \times d } , ~ \mathbf { O } _ { h } ^ { ( l ) } ~ \in ~ \mathbb { R } ^ { D \times D }$ are the query, key, value and output projection matrices for the $h ^ { \mathrm { t h } }$ head and $l ^ { \mathrm { t h } }$ layer, and $\begin{array} { r } { d = \frac { D } { H } } \end{array}$ is the dimension of each head. LN stands for layer normalization, MHSA stands for multi-head self-attention and, FF stands for feed-forward layer.

The conditioning is defined as follows

$$
C o n d i t i o n ( \mathbf { E } ^ { ( l - 1 ) } ) = \hat { \mathbf { Y } } ^ { ( l - 1 ) } P e r c D e c ( \mathbf { E } ^ { ( l - 1 ) } ) \mathbf { W } _ { c }
$$

$$
\begin{array} { r } { \hat { \mathbf { Y } } ^ { ( l - 1 ) } = \sigma ( \mathbf { E } ^ { ( l - 1 ) } P e r c D e c ( \mathbf { E } ^ { ( l - 1 ) } ) ^ { \top } ) , } \end{array}\tag{10}
$$

(11)

where PercDec is the Perceiver-based attractor decoder, $\mathbf { W } _ { c } ~ \in ~ \mathbb { R } ^ { D \times D }$ is a learnable parameter that weights the effect of the intermediate attractors on the frame embeddings. The application of the conditioning mechanism allows the intermediate frame embeddings to be contextualized given the attractors². We utilize the term “conditioning”to be consistent with [27].

The decoder makes use of a chain of a few Perceiver blocks as depicted in Figure 3. The set of learnable latents is transformed by each block utilizing the frame embeddings as keys and values. The latents are randomly initialized before starting training and learned during that process. Then, they are fixed at inference time and transformed with the successive application of the Perceiver blocks to be adapted for the given recording.

One could have an equal number of latents and attractors, in which case the latents are an initial representation transformed by the blocks to obtain the attractors. In practice, we observed that this leads to instability in the training and that obtaining the attractors as the linear combination of a larger set of (transformed) latents performed better. More formally,