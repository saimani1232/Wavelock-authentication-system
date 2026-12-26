## Face anchor {#sec:face-anchor}

It is important to note that the face check plays a crucial role in confirming that the person performing the gesture is the enrolled user. Faces are found by the YuNet detector [8] with a score threshold of 0.70, and the largest face is passed to `utils/face_auth.py:extract_face_embedding`, which returns a 128-dimensional embedding [@zhong2021sface; @wu2023yunet].

The cosine similarity $s$ is mapped to three tiers with $\theta_F = 0.530$:

$$
c_F(s) = 0.60 + 0.40\,\operatorname{clip}\!\left(\frac{s-\theta_F}{0.78-\theta_F},0,1\right)
$$ {#eq:face-tiers}

Additionally, the attempt is judged over up to 6 frames, as shown in Figure 4.7 and Table 4.3 (see also Section 4.4.13 and @fig:face-zones). In the multimodal benchmark the face stage rejected 100% of stranger faces (SIMULATED), while a single real look-alike scored 0.42 (MEASURED). The function verify_face_over_frames() returns the decision, and gesture_auth.py draws the result [3, 7]. [TODO: details of the 2-D photo observation]

```python
face_ok = True if face_match is None else bool(face_match)
```

![Mapping from SFace cosine similarity to face decision.](../figures/fig_face_score_zones.png){#fig:face-zones width=15.8cm}
