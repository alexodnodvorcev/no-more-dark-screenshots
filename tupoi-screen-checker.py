from PIL import Image
from collections import Counter
import sys


def brightness(rgb):
    """Воспринимаемая яркость по формуле luminance."""
    r, g, b = rgb
    return 0.299 * r + 0.587 * g + 0.114 * b


def is_dark(rgb, threshold=60):
    return brightness(rgb) < threshold


def count_pixel_colors(image_path):
    try:
        with Image.open(image_path) as img:
            if img.mode != 'RGB':
                img = img.convert('RGB')
            pixels = list(img.getdata())
            return Counter(pixels)
    except Exception as e:
        print(f"Ошибка при открытии изображения: {e}", file=sys.stderr)
        sys.exit(1)  # Ошибка открытия — тоже проблема


def main():
    if len(sys.argv) != 2:
        print("Использование: python check_terminal_dark.py <путь_к_изображению>", file=sys.stderr)
        sys.exit(1)

    image_path = sys.argv[1]

    print(image_path)

    color_counts = count_pixel_colors(image_path)
    total_pixels = sum(color_counts.values())
    unique_colors = len(color_counts)

    # Параметры эвристики
    MAX_UNIQUE_COLORS = 50      # Терминал обычно использует мало цветов
    BG_RATIO_THRESHOLD = 0.7    # Фон занимает ≥70%
    DARK_THRESHOLD = 60         # Яркость фона < 60 → тёмный

    # Слишком много цветов → не терминал → всё ок
    if unique_colors > MAX_UNIQUE_COLORS:
        sys.exit(0)

    # Самый частый цвет — предположительно фон
    bg_color, bg_count = color_counts.most_common(1)[0]
    bg_ratio = bg_count / total_pixels

    # Если фон тёмный И доминирует → это тёмный терминал → ОШИБКА
    if bg_ratio >= BG_RATIO_THRESHOLD and is_dark(bg_color, DARK_THRESHOLD):
        print(f"ОШИБКА: изображение '{image_path}' похоже на тёмный скриншот терминала!", file=sys.stderr)
        print(f"  Фон: {bg_color}, яркость: {brightness(bg_color):.1f}, доля: {bg_ratio:.1%}", file=sys.stderr)
        print(f"  Уникальных цветов: {unique_colors}", file=sys.stderr)
        sys.exit(1)  # Код ошибки — запретить использование
    else:
        # Светлый фон или недоминирующий — всё в порядке
        sys.exit(0)


if __name__ == "__main__":
    main()
