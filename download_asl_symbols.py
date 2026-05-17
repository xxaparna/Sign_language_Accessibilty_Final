import os
from PIL import Image, ImageDraw, ImageFont

OUTPUT_DIR = os.path.join("sign_language_data", "datasets", "asl_alphabet")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Real ASL hand shapes drawn as simple diagrams
# Each tuple: (finger pattern, thumb, description)
# Fingers: [pinky, ring, middle, index] 1=up 0=down
# We'll draw actual hand shapes

def draw_hand(draw, cx, cy, fingers, thumb_out, thumb_up=False, crossed=False, bent_index=False):
    """Draw a simplified hand shape."""
    palm_w, palm_h = 55, 60
    px = cx - palm_w // 2
    py = cy

    # Palm
    draw.rounded_rectangle([px, py, px+palm_w, py+palm_h], radius=10, fill="#FDDCB5", outline="#C8965A", width=2)

    # Fingers [pinky, ring, middle, index]
    finger_x = [px+8, px+18, px+30, px+42]
    finger_w = 9
    for i, up in enumerate(fingers):
        fx = finger_x[i]
        if up:
            fh = 38 if i == 2 else 32  # middle finger taller
            draw.rounded_rectangle([fx, py-fh, fx+finger_w, py+8], radius=5, fill="#FDDCB5", outline="#C8965A", width=2)
        else:
            draw.rounded_rectangle([fx, py+10, fx+finger_w, py+28], radius=4, fill="#F0C090", outline="#C8965A", width=1)

    # Thumb
    if thumb_out:
        draw.rounded_rectangle([px-18, py+10, px-2, py+26], radius=5, fill="#FDDCB5", outline="#C8965A", width=2)
    elif thumb_up:
        draw.rounded_rectangle([px-14, py-20, px-2, py+10], radius=5, fill="#FDDCB5", outline="#C8965A", width=2)
    else:
        draw.rounded_rectangle([px+2, py+30, px+16, py+44], radius=4, fill="#F0C090", outline="#C8965A", width=1)

# ASL letter configurations
ASL_HANDS = {
    'A': dict(fingers=[0,0,0,0], thumb_out=False, desc="Fist, thumb\non side"),
    'B': dict(fingers=[1,1,1,1], thumb_out=False, desc="Flat hand,\nthumb folded"),
    'C': dict(fingers=[0,0,0,0], thumb_out=True, desc="Curved C\nshape"),
    'D': dict(fingers=[0,1,1,1], thumb_out=True, desc="Index up,\nothers to thumb"),
    'E': dict(fingers=[0,0,0,0], thumb_out=False, desc="Fingers bent\ndown"),
    'F': dict(fingers=[1,1,1,0], thumb_out=True, desc="Index+thumb\ncircle"),
    'G': dict(fingers=[0,0,0,1], thumb_out=True, desc="Index points\nsideways"),
    'H': dict(fingers=[0,0,1,1], thumb_out=False, desc="Index+middle\nsideways"),
    'I': dict(fingers=[1,0,0,0], thumb_out=False, desc="Pinky up"),
    'J': dict(fingers=[1,0,0,0], thumb_out=False, desc="Pinky up\n+ J motion"),
    'K': dict(fingers=[0,0,1,1], thumb_out=True, desc="Index+middle\nup, thumb mid"),
    'L': dict(fingers=[0,0,0,1], thumb_out=False, thumb_up=True, desc="L-shape\nindex+thumb"),
    'M': dict(fingers=[0,0,0,0], thumb_out=False, desc="3 fingers\nover thumb"),
    'N': dict(fingers=[0,0,0,0], thumb_out=False, desc="2 fingers\nover thumb"),
    'O': dict(fingers=[0,0,0,0], thumb_out=True, desc="All fingers\ncurve to O"),
    'P': dict(fingers=[0,0,1,1], thumb_out=True, desc="K shape\npointing down"),
    'Q': dict(fingers=[0,0,0,1], thumb_out=True, desc="G shape\npointing down"),
    'R': dict(fingers=[0,0,1,1], thumb_out=False, desc="Index+middle\ncrossed"),
    'S': dict(fingers=[0,0,0,0], thumb_out=False, desc="Fist, thumb\nover fingers"),
    'T': dict(fingers=[0,0,0,0], thumb_out=False, desc="Thumb between\nindex+middle"),
    'U': dict(fingers=[0,0,1,1], thumb_out=False, desc="Index+middle\ntogether up"),
    'V': dict(fingers=[0,0,1,1], thumb_out=False, desc="V shape\nindex+middle"),
    'W': dict(fingers=[0,1,1,1], thumb_out=False, desc="3 fingers up\nspread"),
    'X': dict(fingers=[0,0,0,1], thumb_out=False, desc="Index finger\nhooked"),
    'Y': dict(fingers=[1,0,0,0], thumb_out=False, thumb_up=True, desc="Thumb+pinky\nout"),
    'Z': dict(fingers=[0,0,0,1], thumb_out=False, desc="Index draws\nZ in air"),
}

def create_asl_image(letter, config, size=(300, 380)):
    img = Image.new('RGB', size, '#0f0f1a')
    draw = ImageDraw.Draw(img)
    W, H = size

    # Background gradient effect
    for i in range(H):
        alpha = int(20 + (i/H) * 15)
        draw.line([(0, i), (W, i)], fill=(15, 15, int(26 + i/H*20)))

    # Card
    draw.rounded_rectangle([12, 12, W-12, H-12], radius=20,
                           fill='#1a1a2e', outline='#7c6aff', width=2)

    # Top accent bar
    draw.rounded_rectangle([12, 12, W-12, 58], radius=20, fill='#22223a')
    draw.rectangle([12, 38, W-12, 58], fill='#22223a')

    # Letter badge top left
    draw.rounded_rectangle([22, 18, 62, 52], radius=10, fill='#7c6aff')

    try:
        font_big = ImageFont.truetype("arialbd.ttf", 22)
        font_med = ImageFont.truetype("arialbd.ttf", 16)
        font_sm = ImageFont.truetype("arial.ttf", 13)
        font_label = ImageFont.truetype("arial.ttf", 11)
    except:
        font_big = font_med = font_sm = font_label = ImageFont.load_default()

    # Letter in badge
    draw.text((42, 35), letter, fill='white', font=font_big, anchor='mm')

    # "ASL" text
    draw.text((W//2 + 10, 35), "ASL ALPHABET", fill='#7070a0', font=font_label, anchor='mm')

    # Hand drawing area
    hand_area_y = 75
    draw.rounded_rectangle([30, hand_area_y, W-30, 240],
                           radius=15, fill='#12122a', outline='#2a2a4a', width=1)

    # Draw hand
    cx = W // 2
    cy = hand_area_y + 45
    draw_hand(draw, cx, cy,
              fingers=config['fingers'],
              thumb_out=config.get('thumb_out', False),
              thumb_up=config.get('thumb_up', False))

    # Big letter display
    draw.text((W//2, 258), letter, fill='#7c6aff', font=font_big, anchor='mm')

    # Divider
    draw.line([(40, 272), (W-40, 272)], fill='#2a2a4a', width=1)

    # Description
    desc = config['desc']
    lines = desc.split('\n')
    y_start = 285
    for i, line in enumerate(lines):
        draw.text((W//2, y_start + i*20), line, fill='#a0a0c0', font=font_sm, anchor='mm')

    # Bottom accent
    draw.rounded_rectangle([W//2-30, H-38, W//2+30, H-18],
                           radius=10, fill='#7c6aff')
    draw.text((W//2, H-28), letter, fill='white', font=font_med, anchor='mm')

    return img

print("Generating real-style ASL hand shape images...\n")
for letter, config in ASL_HANDS.items():
    path = os.path.join(OUTPUT_DIR, f"{letter.lower()}.png")
    img = create_asl_image(letter, config)
    img.save(path, 'PNG')
    print(f"  ✅ {letter} → {letter.lower()}.png")

print(f"\n✅ All 26 ASL images regenerated in {OUTPUT_DIR}")
print("Restart your backend server for changes to take effect.")