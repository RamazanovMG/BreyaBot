
from pynput import mouse, keyboard

import time
from numpy import random

CLICK_LOCATION_DICT = {
    'PLAY_GAME': (1741, 1003),
    'PLAY_FIRST': (888, 502),
    'KEEP_HAND':(1135, 876),
    'LEFTMOST_HAND': (412, 806),
    'DECK': (177, 773),
    'PASS': (1687, 950),
    'OPPONENT': (961, 112),
    'CENTER': (720, 400),
    'DIALOG_DONE': (958, 874),
    # 'RIGHT_EDGE': (1534, 466),
    'SAFE_CORNER': (94, 978),
    'RECENTLY_PLAYED': (1858, 129),
    'HOME': (101, 25),
}


mouse = mouse.Controller()
kboard = keyboard.Controller()

def click(x,y):
    time.sleep(abs(random.normal(0.1)))
    mouse.position = (x, y)
    time.sleep(abs(random.normal(0.1)))
    with kboard.pressed(keyboard.Key.shift):
        kboard.press(keyboard.Key.space)

def click_down(x,y):
    time.sleep(abs(random.normal(0.1)))
    mouse.position = (x, y)
    time.sleep(abs(random.normal(0.1)))
    with kboard.pressed(keyboard.Key.shift):
        kboard.press(',')

def click_up(x,y):
    time.sleep(abs(random.normal(0.1)))
    mouse.position = (x, y)
    time.sleep(abs(random.normal(0.1)))
    with kboard.pressed(keyboard.Key.shift):
        kboard.press('.')

def click_on(item):
    try:
        (x,y) = CLICK_LOCATION_DICT[item]
    except FileNotFoundError as e:
        print('unknown item', item)

    click(x,y)
    print(f'BreyaBot: {item} clicked')

def move_card(x1, y1, x2, y2):
    # click_down(x1,y1)
    click(x1,y1)
    # click_up(x2,y2)
    click(x2,y2)
    print(f'BreyaBot: moved card from ({int(x1)},{int(y1)}) -> ({int(x2)},{int(y2)})')


def print_coord():
    print(mouse.position)

# def playCardAt(window_info, card_tl_corner):
#     x1 = card_tl_corner[0]
#     y1 = card_tl_corner[1]
#
#     if x1 > 700:
#         x1 -= random.randint(70,150)
#     elif x1 < 500:
#         x1 -= random.randint(40,100)
#     y1 -= random.randint(10,50)
#
#     x_center = window_info['width'] / 2
#     y_center = window_info['height'] / 2
#
#     move_card(x1, y1, x_center, y_center)

def playCardAt(window_info, card_tl_corner):
    # исходные координаты топ-левого угла карты
    x1, y1 = card_tl_corner

    # центр окна (абсолютные координаты относительно окна)
    x_center = window_info['width_fullscreen']  / 2
    y_center = window_info['height_fullscreen'] / 2

    # поправка по 5%:
    # - по X: отступаем на 5% от разницы между картой и центром
    x1 = x1 + 0.1 * x_center
    # - по Y: отнимаем 5% от координаты центра
    y1 = y1 + 0.1 * y_center

    # приведение к целым и запуск перетягивания
    x1 = int(x1)
    y1 = int(y1)
    x_center = int(960)
    y_center = int(684)

    move_card(x1, y1, x_center, y_center)


# def playCardAt(window_info, card_tl_corner):
#     # card_tl_corner уже абсолютные экранные координаты [x, y]
#     x, y = card_tl_corner
#
#     # вместо «–=random» делаем +=, чтобы попасть внутрь карты
#     if x > window_info['x'] + 700:
#         x += random.randint(70, 150)
#     elif x < window_info['x'] + 500:
#         x += random.randint(40, 100)
#         y += random.randint(10, 50)
#     else:
#         # чтобы не кликать всегда строго по углу
#         x += random.randint(30, 80)
#         y += random.randint(20, 60)
#
#     # теперь центр окна тоже в абсолютных координатах:
#     x_center = window_info['x'] + window_info['width_fullscreen'] // 2
#     y_center = window_info['y'] + window_info['height_fullscreen'] // 2
#
#     # и всё: теперь move_card будет таскать именно от подсветки в центр поля
#     move_card(x, y, x_center, y_center)
