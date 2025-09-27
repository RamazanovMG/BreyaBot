import json
import os
import sys
from pathlib import Path
import mss
import numpy as np
import cv2
import win32gui

# Папка для сохранения координат и реф-картинок
CONFIG_PATH = Path(__file__).parent / "view_locations.json"
REF_DIR = Path(__file__).parent / "ref_images_updated"
REF_DIR.mkdir(exist_ok=True)

WINDOW_TITLE = "MTGA"


def find_mtga_window():
    """Найдти окно MTGA и вернуть его абсолютные координаты и hwnd"""
    win = {}
    def enum_cb(hwnd, _):
        if win32gui.IsWindowVisible(hwnd) and WINDOW_TITLE in win32gui.GetWindowText(hwnd):
            rect = win32gui.GetWindowRect(hwnd)
            win['hwnd'] = hwnd
            win['x1'], win['y1'], x2, y2 = rect
            win['x2'], win['y2'] = x2, y2
    win32gui.EnumWindows(enum_cb, None)
    if 'hwnd' not in win:
        print("Ошибка: окно MTGA не найдено.")
        sys.exit(1)
    return win


def capture_region(win_info, region, save_path):
    """Сделать скриншот указанного абсолютного региона и сохранить"""
    with mss.mss() as sct:
        left, top, right, bottom = region
        img = sct.grab({
            "left": left,
            "top": top,
            "width": right - left,
            "height": bottom - top,
        })
        arr = np.array(img)[:, :, :3]  # BGRA -> BGR
        cv2.imwrite(str(save_path), arr)


def load_config():
    if CONFIG_PATH.exists():
        return json.loads(CONFIG_PATH.read_text())
    return {}


def save_config(config):
    CONFIG_PATH.write_text(json.dumps(config, indent=4, ensure_ascii=False))


def main():
    if len(sys.argv) < 2:
        print("Использование: python calibrate_mtga.py REGION_NAME")
        sys.exit(0)
    region_name = sys.argv[1]

    # найти окно и сохранить координаты
    win = find_mtga_window()
    abs_x, abs_y = win['x1'], win['y1']

    print(f"Калибровка региона: {region_name}")
    input("Переместите курсор в ЛЕВЫЙ-ВЕРХНИЙ угол области и нажмите Enter...")
    x1, y1 = win32gui.GetCursorPos()
    print(f"Угловая точка 1: ({x1}, {y1})")

    input("Переместите курсор в ПРАВЫЙ-НИЖНИЙ угол области и нажмите Enter...")
    x2, y2 = win32gui.GetCursorPos()
    print(f"Угловая точка 2: ({x2}, {y2})")

    # относительные координаты
    rel = [x1 - abs_x, y1 - abs_y, x2 - abs_x, y2 - abs_y]
    print(f"Относительные координаты: {rel}")

    # сохранить в JSON
    config = load_config()
    config[region_name] = rel
    save_config(config)
    print(f"Сохранено в {CONFIG_PATH}")

    # сделать и сохранить скриншот
    img_path = REF_DIR / f"{region_name}.png"
    capture_region(win, (x1, y1, x2, y2), img_path)
    print(f"Скриншот сохранён: {img_path}")

    # Вывести строчку для вставки в код
    print("Добавьте в VIEW_LOCATION:")
    print(f"    '{region_name}': ({rel[0]}, {rel[1]}, {rel[2]}, {rel[3]}),")


if __name__ == '__main__':
    main()
