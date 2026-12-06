# Author request — draft only, not sent

Recipient: Ningning Pan, corresponding author listed in LiteCASS v1,
`nnpan@swufe.edu.cn`. Source: paper front page. Sender identity is not assumed.

Subject: LiteCASS implementation, checkpoint and reproduction details

Hello Dr Pan,

I am evaluating an independent local stereo dialogue/music/SFX separator based
on LiteCASS (arXiv:2609.23453v1). Could you clarify:

1. Are official code, model checkpoints, spatialization scripts or supplementary
   materials available? Please share versioned links, artifact digests and licenses.
2. What are the precise STFT window, integer hop, centering/padding and Nyquist
   mask restoration rules? Is the non-speech mask independently predicted?
3. What are the convolution kernels, biases, normalization/activation ordering,
   skip fusion and decoder channel sizes? Are masks per channel or shared?
4. How do the stated 0.3/1/1 stem weights combine with the intermediate
   non-speech loss in equation 2? What are the Adam defaults and random seeds?
5. What are the exact panning, delay and widening distributions and stereo
   metric definitions? Is the spatialized evaluation split downloadable?
6. If weights are available, what uses, modification, redistribution and
   commercial distribution do their terms permit, including dataset obligations?

We will distinguish an independent implementation from an exact reproduction
and will not claim paper-level performance without actual measurements.

Thank you.

## Delivery status

Not sent. Sending this requires the user's explicit instruction and a sender
account; no message tool or public issue has been used. Author response is not
assumed. This leaves SC-00.02.2 open under the approved plan.
