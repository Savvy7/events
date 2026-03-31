# Image Processing Challenge — Documentation

## Idea & Theme

A single Python script transforms any input image into two thematic outputs:

- **Past** — mimics a degraded early 20th-century photograph using warmth, grain, and physical aging artifacts.
- **Future** — renders a cyberpunk neon-sunset aesthetic with digital corruption and glowing edges, while preserving the natural color of the subject.

The source image used is a bougainvillea flower — its vivid pink naturally complements both a sepia-toned vintage look and a neon-lit cyberpunk palette.

---

## Algorithms Used

### Past Theme
| Effect | Technique |
|---|---|
| Sepia tone | Linear color transform via 3×3 matrix multiply on RGB channels |
| Film grain | Additive Gaussian noise (`σ = 18`) on all channels |
| Lens softness | Gaussian blur (`r = 0.8`) simulating old optics |
| Faded look | Contrast reduction (`factor = 0.82`) via `ImageEnhance` |
| Vignette | Radial distance mask — elliptical falloff from center, multiplied per channel |
| Film scratches | Random horizontal line brightening at randomized y-positions |

### Future Theme
| Effect | Technique |
|---|---|
| Cyberpunk color grade | Per-channel scaling (R↓, G↓, B↑) + linear yellow-to-blue gradient overlay |
| Saturation boost | `ImageEnhance.Color` (`×2.0`) + contrast (`×1.25`) |
| Glitch | Random horizontal `np.roll` shifts on randomized channels and row strips |
| Chromatic aberration | R and B channels shifted ±7px horizontally, G unchanged |
| Scanlines | Every 4th row dimmed by 15% to simulate CRT display |
| Neon edge glow | Canny edge detection → Gaussian blur → yellow-tinted overlay blended onto image |
| Vignette | Same radial mask technique as past theme, stronger falloff (`0.7`) |
