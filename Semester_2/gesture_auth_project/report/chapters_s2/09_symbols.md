| Symbol | Meaning | Defined in |
|---|---|---|
| $A$ | normalised live attempt (pose sequence) | @eq:dtw-only |
| $\mathbf a$ | axis across the palm, from the little-finger knuckle to the index knuckle | @eq:thumb-reach |
| $C_t$, $C_0$ | normalised cumulative landmark motion up to frame $t$ | @eq:trim |
| $c_A$, $c_K$ | anatomy (hand-shape) and kinematic confidences | @sec:existing-1-s2 |
| $D_{\mathrm{DTW}}$ | dynamic time warping distance between two pose sequences | @eq:dtw-only |
| $\mathbf e_r$, $\mathbf e_l$ | right and left eye centres of a YuNet face detection | @eq:yaw-proxy |
| $k$ | number of nearest neighbours in the DTW-KNN baseline (3) | @sec:existing-2-s2 |
| $L$ | number of lockouts since the last granted attempt | @eq:lockout |
| $m_t$ | summed landmark motion between frames $t-1$ and $t$ | @eq:trim |
| $N$ | number of frames of a recording | @eq:trim |
| $\mathbf n$ | nose tip of a YuNet face detection | @eq:yaw-proxy |
| $n$, $n_F$ | number of sampled frames in the face check; number of them with a detected face | @eq:face-majority |
| $P_{\text{face}}$, $P_{\text{no face}}$ | chance that a pre-recorded video passes the liveness challenge | @eq:liveness-chance |
| $\mathbf p_{t,k}$ | image coordinates $(x, y)$ of landmark $k$ in frame $t$ | @eq:trim |
| $\mathbf q_k$ | 2-D position of landmark $k$ with $x$ scaled by the frame aspect ratio | @eq:thumb-reach |
| $r_{\mathrm{thumb}}$ | sideways reach of the thumb tip beyond the index knuckle, in palm widths | @eq:thumb-reach |
| $\tilde s$ | median SFace cosine similarity over the sampled frames with a face | @eq:face-majority |
| $T_i$, $T^{\mathrm{anchor}}_j$ | stored template $i$; anchor template $j$ (templates before the first aging update) | @eq:dtw-only, @eq:aging-anchor |
| $t_{\mathrm{lock}}$ | duration of a lockout | @eq:lockout |
| $\theta$, $\theta_{\mathrm{anchor}}$ | per-user DTW threshold; DTW threshold recorded with the aging anchor | @eq:dtw-only, @eq:aging-anchor |
| $\psi$ | yaw proxy: horizontal nose offset from the eye midpoint in inter-eye distances | @eq:yaw-proxy |
