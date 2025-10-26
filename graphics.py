from PIL import Image, ImageDraw, ImageFont

def generate_image(board):
    tile_size = 100
    border_size = 5
    img_size = tile_size * 4 + border_size * 5
    img = Image.new("RGB", (img_size, img_size), color=(80, 40, 40))
    draw = ImageDraw.Draw(img)

    colors = {
        0: (255, 255, 255),
        2: (193, 6, 37),
        4: (231, 186, 0),
        8: (25, 138, 0),
        16: (65, 155, 210),
        32: (255, 112, 112),
        64: (235, 235, 17),
        128: (44, 122, 92),
        256: (165, 229, 255),
        512: (43, 56, 105),
        1024: (89, 4, 4),
        2048: (0, 0, 0),
    }

    # Используем Arial
    try:
        font = ImageFont.truetype("arial.ttf", 40)  # Шрифт Arial
    except:
        font = ImageFont.load_default()  # На случай, если шрифт недоступен

    for r in range(4):
        for c in range(4):
            value = board[r][c]
            color = colors.get(value, (60, 58, 50))  # Цвет по умолчанию
            x = border_size + c * (tile_size + border_size)
            y = border_size + r * (tile_size + border_size)
            draw.rectangle([x, y, x + tile_size, y + tile_size], fill=color)

            if value != 0:
                text = str(value)
                bbox = draw.textbbox((0, 0), text, font=font)
                text_width, text_height = bbox[2] - bbox[0], bbox[3] - bbox[1]
                draw.text(
                    (x + (tile_size - text_width) // 2, y + (tile_size - text_height) // 2),
                    text,
                    fill=(255, 255, 255),  # Белый текст
                    font=font,
                )

    return img