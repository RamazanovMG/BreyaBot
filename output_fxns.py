import win32gui
from PIL import ImageGrab
import numpy as np
import cv2
from scipy import ndimage

from util_fxns import areImgsSimilar

VIEW_LOCATION_DICT = {
    'HOME_MENU_C1': (44, 0),
    'HOME_MENU_C2': (165, 76),
    'KEEP_HAND_C1': (1002, 848),
    'KEEP_HAND_C2': (1266, 897),
    'PASS_BUTTON_C1': (1657, 925),
    'PASS_BUTTON_C2': (1708, 975),
    'BLOCK_BUTTON_C1': (1654, 925),
    'BLOCK_BUTTON_C2': (1897, 972),
    'VIEW_BATTLEFIELD_C1': (1672, 23),
    'VIEW_BATTLEFIELD_C2': (1722, 78),
    'BLACK_BAR_C1': (0, 23),
    'BLACK_BAR_C2': (1920, 78),
    'DIALOG_DONE_BUTTON_C1': (824, 846),
    'DIALOG_DONE_BUTTON_C2': (1091, 898),
    'blue_pass_C1': (1657, 927),
    'blue_pass_C2': (1890, 970),
    'orange_pass_C1': (1659, 926),
    'orange_pass_C2': (1887, 971),
    'CLAIM_C1': (1621, 982),
    'CLAIM_C2': (1850, 1030),
}

REF_IMG_DICT = {
    'BLOCK_BUTTON': cv2.imread('./ref_images/BLOCK_BUTTON.png'),
    'corner_mask_0': cv2.imread('./ref_images/corner_mask_0.png'),
    'corner_mask_1': cv2.imread('ref_images/corner_mask_1.png'),
    'corner_mask': cv2.imread('./ref_images/corner_mask.png'),
    'HOME_MENU': cv2.imread('./ref_images/HOME_MENU.png'),
    'KEEP_HAND': cv2.imread('./ref_images/KEEP_HAND.png'),
    'PASS_BUTTON': cv2.imread('./ref_images/PASS_BUTTON.png'),
    'VIEW_BATTLEFIELD': cv2.imread('./ref_images/VIEW_BATTLEFIELD.png'),
    'BLACK_BAR': cv2.imread('./ref_images/BLACK_BAR.png'),
    'DIALOG_DONE_BUTTON': cv2.imread('./ref_images/blockers_done.png'),
    'blue_pass': cv2.imread('./ref_images/blue_pass.png'),
    'orange_pass': cv2.imread('./ref_images/orange_pass.png'),
    'CLAIM': cv2.imread('./ref_images/CLAIM.png'),
}

WINDOW_STRING = 'MTGA'

def get_window_info():
    # set window info
    window_info = {}
    win32gui.EnumWindows(set_window_coordinates, window_info)
    
    # make sure MTGA resolution is 1920x1080 and full screen
    window_info['width_fullscreen'] = 1920
    window_info['height_fullscreen'] = 1080
    return window_info


# sets L2 window coordinates
def set_window_coordinates(hwnd, window_info):
    if win32gui.IsWindowVisible(hwnd):
        if WINDOW_STRING == win32gui.GetWindowText(hwnd):
            rect = win32gui.GetWindowRect(hwnd)
            x = rect[0]
            y = rect[1]
            w = rect[2] - x
            h = rect[3] - y
            window_info['x'] = x
            window_info['y'] = y
            window_info['width'] = w
            window_info['height'] = h
            window_info['name'] = win32gui.GetWindowText(hwnd)
            window_info['hwnd'] = hwnd
            win32gui.SetForegroundWindow(hwnd)

def isLoadingScreen(full_screen_img):
    return onScreen('BLACK_BAR', full_screen_img, cutoff=1000)

def onKeepHand(full_screen_img):
    return onScreen('KEEP_HAND', full_screen_img)

def onHomeMenu(full_screen_img):
    return onScreen('HOME_MENU', full_screen_img) or onScreen('CLAIM', full_screen_img)

def hasPriority(full_screen_img):
    return onScreen('PASS_BUTTON', full_screen_img, cutoff=6000)

def hasPriority_blue_pass(full_screen_img):
    return onScreen('blue_pass', full_screen_img, cutoff=6000)

def hasPriority_orange_pass(full_screen_img):
    return onScreen('orange_pass', full_screen_img, cutoff=6000)

def hasBlockingPriority(full_screen_img):
    return onScreen('BLOCK_BUTTON', full_screen_img, cutoff=7500)

def isDialog(full_screen_img):
    return onScreen('DIALOG_DONE_BUTTON', full_screen_img)

def isGameOver(full_screen_img):
    return onScreen('VIEW_BATTLEFIELD', full_screen_img, cutoff=5000)

def onScreen(element_to_look_for, full_screen_img, cutoff=10000, save_img=False):
    (x1, y1) = VIEW_LOCATION_DICT[f'{element_to_look_for}_C1']
    (x2, y2) = VIEW_LOCATION_DICT[f'{element_to_look_for}_C2']
    img = full_screen_img[y1:y2,x1:x2]
    if save_img:
        print('saving example image:')
        cv2.imwrite(f'test_{element_to_look_for}.png', img)
    ref_img = REF_IMG_DICT[element_to_look_for]
    return areImgsSimilar(img, ref_img, cutoff=cutoff)

def get_game_state(window_info):
    
    ret, img = get_full_screen(window_info)
    if ret:
        if onHomeMenu(img):
            return 'HOMESCREEN'
        elif isLoadingScreen(img):
            return 'LOADSCREEN'
        elif onKeepHand(img):
            return 'MULLIGAN'
        elif hasPriority(img):
            return 'PRIORITY'
        elif hasPriority_blue_pass(img):
            return 'PRIORITY'
        elif hasPriority_orange_pass(img):
            return 'PRIORITY'
        elif hasBlockingPriority(img):
            return 'BLOCKING'
        elif isDialog(img):
            return 'DIALOG'
        elif isGameOver(img):
            return 'ENDOFGAME'
    else:
        return 'INACTIVE'

def game_is_active():
    if WINDOW_STRING == win32gui.GetWindowText(win32gui.GetForegroundWindow()):
        return True
    else: 
        return False


def get_hand_region(window_info):
    x1 = window_info['x']
    x2 = window_info['x'] + window_info['width_fullscreen']
    y1 = window_info['height_fullscreen'] - 200
    y2 = window_info['height_fullscreen']
    return get_screenshot(window_info, x1, y1, x2, y2)

def get_full_screen(window_info):
    x1 = window_info['x'] 
    x2 = window_info['x'] + window_info['width_fullscreen'] 
    y1 = window_info['y'] 
    y2 = window_info['y'] + window_info['height_fullscreen'] 
    return get_screenshot(window_info, x1, y1, x2, y2)

def get_screenshot(window_info, x1, y1, x2, y2):
    # win32gui.SetForegroundWindow(window_info['hwnd'])

    ret = game_is_active()

    if ret:
        box = (x1, y1, x2, y2)
        screen = ImageGrab.grab(box)
        img = np.array(screen.getdata(), dtype=float).reshape((screen.size[1], screen.size[0], 3))
        img_reversed = img.copy()
        img_reversed[:,:,0] = img[:,:,2]
        img_reversed[:,:,2] = img[:,:,0]
    else:
        img_reversed = np.zeros((window_info['height_fullscreen'], window_info['width_fullscreen'], 3))

    return ret, img_reversed


def locate_leftmost_playable_card(window_info):

    highlight_color = [255,255,0]
    # lower_bound = np.uint8([254,254,0])
    # upper_bound = np.uint8([255,255,0])
    lower_bound = np.uint8([200, 200, 0])  # B ≥ 200, G ≥ 200, R ≥ 0
    upper_bound = np.uint8([255, 255, 50])  # B ≤ 255, G ≤ 255, R ≤ 50

    ret, hand_img = get_hand_region(window_info)
    if not ret:
        # print('not ret')
        return False, []

    mask = cv2.inRange(hand_img, lower_bound, upper_bound)
    mask = mask.astype(np.float32)

    template = REF_IMG_DICT['corner_mask_1']
    template = cv2.cvtColor(template.astype(np.float32),cv2.COLOR_BGR2GRAY)
    w, h = template.shape

    leftmost_pt = (mask.shape[1], 0)
    isPlayableCard = False

    for theta in [0, -10, 10]:
        template_rotated = ndimage.rotate(template, theta)
        res = cv2.matchTemplate(mask, template_rotated, cv2.TM_CCOEFF_NORMED)
        threshold = 0.55
        loc = np.where(res >= threshold)
        for pt in zip(*loc[::-1]):
            if pt[0] < leftmost_pt[0]:
                leftmost_pt = pt


    if leftmost_pt[0] < mask.shape[1]:
        isPlayableCard = True
    leftmost_pt_full_image = [leftmost_pt[0], leftmost_pt[1] + window_info['height_fullscreen'] - 200]
    return isPlayableCard, leftmost_pt_full_image