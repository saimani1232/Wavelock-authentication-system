## Face Anchor {#sec:face-anchor}

The face check confirms that the person performing the gesture is the enrolled user. The YuNet detector [8] finds faces with a score threshold of 0.7, and the largest face goes to the embedding function, which returns a 128-dimensional embedding [@zhong2021sface].

The cosine similarity $s$ is mapped to three tiers with $\theta_F = 0.53$:

$$
c_F(s) = 0.60 + 0.40\,\operatorname{clip}\!\left(\frac{s-\theta_F}{0.78-\theta_F},0,1\right)
$$ {#eq:face-tiers}

The attempt is judged over several frames (Figure 4.8, Table 4.3; see also Section 4.4.13 and @fig:face-zones). In testing, the face stage rejected every stranger (simulated), and one real look-alike scored 0.42 (MEASURED). The decision comes from verify_face_over_frames(), and the dashboard draws the result [3, 7].

```python
face_ok = bool(face_match)
```

![Mapping from SFace cosine similarity to face decision.](../figures/fig_face_zones.png){#fig:face-zones width=15.8cm}
