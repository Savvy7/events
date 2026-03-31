import cv2
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance, ImageDraw
import random
import sys
import os

def load_image(path, size=(1080, 1350)):
    img = Image.open(path).convert("RGB")
    img = img.resize(size, Image.LANCZOS)
    return img

# ============================================================
#  PAST THEME  — sepia, grain, scratches, vignette, border
# ============================================================
def past_theme(img_path, output_path):
    img = load_image(img_path)
    img_np = np.array(img)

    # 1. Sepia
    sepia_filter = np.array([[0.272, 0.534, 0.131],
                              [0.349, 0.686, 0.168],
                              [0.393, 0.769, 0.189]])
    sepia = np.clip(img_np @ sepia_filter.T, 0, 255).astype(np.uint8)

    # 2. Film grain
    grain = np.random.normal(0, 18, sepia.shape).astype(np.int16)
    grained = np.clip(sepia.astype(np.int16) + grain, 0, 255).astype(np.uint8)

    # 3. Lens softness
    soft = Image.fromarray(grained).filter(ImageFilter.GaussianBlur(radius=0.8))

    # 4. Faded contrast
    faded = ImageEnhance.Contrast(soft).enhance(0.82)
    faded_np = np.array(faded)

    # 5. Vignette
    h, w = faded_np.shape[:2]
    Y, X = np.ogrid[:h, :w]
    dist = np.sqrt(((X - w/2)/(w/2))**2 + ((Y - h/2)/(h/2))**2)
    mask = np.clip(1 - dist * 0.55, 0, 1)
    vignetted = np.clip(faded_np.astype(np.float32) * mask[..., None], 0, 255).astype(np.uint8)

    # 6. Film scratches
    for _ in range(6):
        y = random.randint(0, h - 1)
        x0 = random.randint(0, w // 2)
        length = random.randint(80, 300)
        vignetted[y, x0:x0+length] = np.clip(
            vignetted[y, x0:x0+length].astype(int) + 60, 0, 255)

    # 7. Aged parchment border
    final = Image.fromarray(vignetted)
    b = 30
    bordered = Image.new("RGB", (final.width + b*2, final.height + b*2), (210, 190, 155))
    bordered.paste(final, (b, b))

    bordered.save(output_path, quality=92)
    print(f"[PAST]   Saved → {output_path}")


# ============================================================
#  FUTURE THEME — cyberpunk, neon blue/yellow, glitch, glow
# ============================================================
def future_theme(img_path, output_path):
    img = load_image(img_path)
    img_np = np.array(img)

    # 1. Cyberpunk color grade (blue leaves, preserve pink flower)
    result = img_np.astype(np.float32)
    result[:,:,0] = np.clip(result[:,:,0] * 0.85, 0, 255)
    result[:,:,1] = np.clip(result[:,:,1] * 0.75, 0, 255)
    result[:,:,2] = np.clip(result[:,:,2] * 1.6 + 40, 0, 255)

    # Yellow-to-blue gradient overlay
    h, w = result.shape[:2]
    for y in range(h):
        t = y / h
        r_o = int(0   * (1-t) + 220 * t)
        g_o = int(20  * (1-t) + 220 * t)
        b_o = int(180 * (1-t) + 0   * t)
        a = 0.18
        result[y,:,0] = np.clip(result[y,:,0]*(1-a) + r_o*a, 0, 255)
        result[y,:,1] = np.clip(result[y,:,1]*(1-a) + g_o*a, 0, 255)
        result[y,:,2] = np.clip(result[y,:,2]*(1-a) + b_o*a, 0, 255)
    graded = result.astype(np.uint8)

    # 2. Saturation + contrast boost
    pil = Image.fromarray(graded)
    pil = ImageEnhance.Color(pil).enhance(2.0)
    pil = ImageEnhance.Contrast(pil).enhance(1.25)
    graded = np.array(pil)

    # 3. Glitch (random RGB channel shifts)
    glitched = graded.copy()
    for _ in range(30):
        y = random.randint(0, h - 1)
        gh = random.randint(1, 8)
        shift = random.randint(-25, 25)
        ch = random.randint(0, 2)
        strip = glitched[y:y+gh, :, ch].copy()
        glitched[y:y+gh, :, ch] = np.roll(strip, shift, axis=1)

    # 4. Chromatic aberration
    r = np.roll(glitched[:,:,0], -7, axis=1)
    g = glitched[:,:,1]
    b = np.roll(glitched[:,:,2],  7, axis=1)
    aberrated = np.stack([r, g, b], axis=2)

    # 5. Scanlines
    scanned = aberrated.astype(np.float32)
    for y in range(0, h, 4):
        scanned[y] *= 0.85
    scanned = np.clip(scanned, 0, 255).astype(np.uint8)

    # 6. Neon yellow edge glow
    gray = cv2.cvtColor(scanned, cv2.COLOR_RGB2GRAY)
    edges = cv2.Canny(gray, 60, 160)
    edges_blur = cv2.GaussianBlur(edges, (5, 5), 0)
    edge_color = np.zeros_like(scanned)
    edge_color[:,:,0] = edges_blur  # yellow = R+G
    edge_color[:,:,1] = edges_blur
    glow = np.clip(scanned.astype(np.int32) + edge_color.astype(np.int32), 0, 255).astype(np.uint8)

    # 7. Dark vignette
    Y, X = np.ogrid[:h, :w]
    dist = np.sqrt(((X - w/2)/(w/2))**2 + ((Y - h/2)/(h/2))**2)
    mask = np.clip(1 - dist * 0.7, 0, 1)
    vignetted = np.clip(glow.astype(np.float32) * mask[..., None], 0, 255).astype(np.uint8)

    # 8. Neon border (cyan-blue outer, electric yellow inner) — no text
    final = Image.fromarray(vignetted)
    b = 20
    bordered = Image.new("RGB", (final.width + b*2, final.height + b*2), (0, 0, 0))
    bordered.paste(final, (b, b))
    draw = ImageDraw.Draw(bordered)
    for i, color in enumerate([(0, 220, 255), (220, 255, 0)]):
        off = i * 5
        draw.rectangle([off, off, bordered.width-1-off, bordered.height-1-off], outline=color, width=2)

    bordered.save(output_path, quality=93)
    print(f"[FUTURE] Saved → {output_path}")


# ============================================================
#  MAIN
# ============================================================
if __name__ == "__main__":

    input_path = "test.jpg"
    base = os.path.splitext(os.path.basename(input_path))[0]
    out_dir = os.getcwd()

    past_out   = os.path.join(out_dir, f"{base}_past.jpg")
    future_out = os.path.join(out_dir, f"{base}_future.jpg")

    past_theme(input_path, past_out)
    future_theme(input_path, future_out)

    print("\nDone! Both outputs saved.")