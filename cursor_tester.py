import keyboard  # pip install keyboard
import win32gui

def print_mouse_pos():
    x, y = win32gui.GetCursorPos()
    print(f"Cursor at: ({x}, {y})")

keyboard.add_hotkey('ctrl+alt+p', print_mouse_pos)
print("Нажмите Ctrl+Alt+P, чтобы узнать позицию мыши")
keyboard.wait('esc')  # esc — выход