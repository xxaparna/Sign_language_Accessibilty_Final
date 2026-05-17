import os
from PIL import Image, ImageDraw, ImageFont
import json

# ASL finger descriptions for each letter (simplified visual guide)
ASL_DESCRIPTIONS = {
    'A': 'Fist with\nthumb on side',
    'B': 'Flat hand\nfingers together\nthumb folded',
    'C': 'Curved hand\nlike letter C',
    'D': 'Index up\nothers curl\nto thumb',
    'E': 'Fingers bent\ncurled down\nto thumb',
    'F': 'Index+thumb\ncircle, others up',
    'G': 'Index points\nside, thumb out',
    'H': 'Index+middle\npoint sideways',
    'I': 'Pinky up\nfist position',
    'J': 'Pinky up\ndraw J motion',
    'K': 'Index+middle up\nthumb between',
    'L': 'L-shape\nindex up\nthumb out',
    'M': 'Three fingers\nover thumb',
    'N': 'Two fingers\nover thumb',
    'O': 'All fingers\ncurve to thumb\nO shape',
    'P': 'K shape\npointing down',
    'Q': 'G shape\npointing down',
    'R': 'Index+middle\ncrossed',
    'S': 'Fist with\nthumb over\nfingers',
    'T': 'Thumb between\nindex+middle',
    'U': 'Index+middle\ntogether up',
    'V': 'Index+middle\nV shape up',
    'W': 'Three fingers\nup spread',
    'X': 'Index finger\nhooked/bent',
    'Y': 'Thumb+pinky out\nothers folded',
    'Z': 'Index draws\nZ in air',
}

# Color scheme
COLORS = {
    'background': (245, 245, 250),
    'card_bg': (255, 255, 255),
    'border': (99, 102, 241),        # Indigo
    'letter': (99, 102, 241),        # Indigo
    'letter_small': (79, 70, 229),
    'desc_text': (55, 65, 81),
    'label_bg': (238, 242, 255),
    'shadow': (200, 200, 210),
    'hand_bg': (254, 243, 199),      # Warm yellow for hand area
    'hand_border': (251, 191, 36),
}

def draw_hand_placeholder(draw, cx, cy, radius, letter):
    """Draw a decorative hand placeholder circle with the letter."""
    # Shadow
    draw.ellipse(
        [cx - radius + 4, cy - radius + 4, cx + radius + 4, cy + radius + 4],
        fill=COLORS['shadow']
    )
    # Main circle (hand area)
    draw.ellipse(
        [cx - radius, cy - radius, cx + radius, cy + radius],
        fill=COLORS['hand_bg'],
        outline=COLORS['hand_border'],
        width=4
    )
    # Big letter in center
    try:
        font_big = ImageFont.truetype("arialbd.ttf", 80)
    except:
        try:
            font_big = ImageFont.truetype("Arial Bold.ttf", 80)
        except:
            font_big = ImageFont.load_default()

    # Center the letter
    bbox = draw.textbbox((0, 0), letter, font=font_big)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    draw.text(
        (cx - tw // 2, cy - th // 2 - 5),
        letter,
        fill=COLORS['letter'],
        font=font_big
    )

def create_letter_image(letter, description, output_path, size=(300, 380)):
    """Create a clean ASL letter card image."""
    img = Image.new('RGB', size, COLORS['background'])
    draw = ImageDraw.Draw(img)

    W, H = size

    # Card shadow
    draw.rounded_rectangle(
        [14, 14, W - 6, H - 6],
        radius=18,
        fill=COLORS['shadow']
    )

    # Card background
    draw.rounded_rectangle(
        [10, 10, W - 10, H - 10],
        radius=18,
        fill=COLORS['card_bg'],
        outline=COLORS['border'],
        width=3
    )

    # Top label bar
    draw.rounded_rectangle(
        [10, 10, W - 10, 55],
        radius=18,
        fill=COLORS['label_bg']
    )
    draw.rectangle([10, 35, W - 10, 55], fill=COLORS['label_bg'])

    # "ASL" label
    try:
        font_label = ImageFont.truetype("arial.ttf", 16)
    except:
        font_label = ImageFont.load_default()

    draw.text((W // 2, 32), "ASL Alphabet", fill=COLORS['letter_small'],
              font=font_label, anchor="mm")

    # Hand placeholder circle
    hand_cx = W // 2
    hand_cy = 155
    hand_radius = 90
    draw_hand_placeholder(draw, hand_cx, hand_cy, hand_radius, letter)

    # Divider line
    draw.line([(30, 255), (W - 30, 255)], fill=COLORS['border'], width=2)

    # Description text
    try:
        font_desc = ImageFont.truetype("arial.ttf", 17)
    except:
        font_desc = ImageFont.load_default()

    lines = description.split('\n')
    y_start = 270
    line_height = 24
    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=font_desc)
        tw = bbox[2] - bbox[0]
        draw.text(
            ((W - tw) // 2, y_start + i * line_height),
            line,
            fill=COLORS['desc_text'],
            font=font_desc
        )

    # Bottom letter badge
    badge_y = H - 38
    draw.rounded_rectangle(
        [W // 2 - 22, badge_y - 14, W // 2 + 22, badge_y + 14],
        radius=10,
        fill=COLORS['border']
    )

    try:
        font_badge = ImageFont.truetype("arialbd.ttf", 18)
    except:
        font_badge = ImageFont.load_default()

    draw.text((W // 2, badge_y), letter, fill=(255, 255, 255),
              font=font_badge, anchor="mm")

    img.save(output_path, 'PNG', quality=95)


def generate_dataset():
    output_dir = os.path.join("sign_language_data", "datasets", "asl_alphabet")
    os.makedirs(output_dir, exist_ok=True)

    print("Generating ASL alphabet images...")
    print(f"Output folder: {output_dir}\n")

    generated = []
    failed = []

    for letter, description in ASL_DESCRIPTIONS.items():
        output_path = os.path.join(output_dir, f"{letter.lower()}.png")
        try:
            create_letter_image(letter, description, output_path)
            generated.append(letter)
            print(f"  ✅ {letter} → {letter.lower()}.png")
        except Exception as e:
            failed.append(letter)
            print(f"  ❌ {letter} failed: {e}")

    # Save metadata
    metadata = {
        "total": len(generated),
        "letters": generated,
        "type": "asl_fingerspelling",
        "image_size": "300x380",
        "format": "png"
    }
    with open(os.path.join(output_dir, "metadata.json"), "w") as f:
        json.dump(metadata, f, indent=2)

    print(f"\n✅ Done! Generated {len(generated)}/26 images")
    print(f"📁 Saved to: {output_dir}")
    if failed:
        print(f"❌ Failed: {failed}")


if __name__ == "__main__":
    generate_dataset()