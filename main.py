from pygame import *
from settings import *

from sounds import load_sounds
from keys import draw_keys, create_key_rects
from buttons import Button
from ui.settings_menu import SettingsMenu
from ui.toggle_switch import ToggleSwitch       # тумблер
from soundgen import generate_random_bank       # генератор звуків

init()
display.set_caption("Piano Game")


sounds = load_sounds(KEYS)          # базова мапа «моїх» звуків: клавіша -> звук
GEN_DIR = "assets/data/sounds"      # куди зберігати згенеровані звуки
generated_sounds = {}               # клавіша -> згенерований звук


my_font = font.SysFont("Arial", 24)
pressed_keys = set()

screen_mode = "main"
settings_menu = None
random_toggle = None                # тут буде тумблер
use_random_sounds = False           # режим: False = свої звуки, True = випадкові

current_volume = 1.0
for s in sounds.values():
    try:
        s.set_volume(current_volume)
    except Exception:
        pass

num_keys = len(KEYS)
keys_list = list(KEYS.keys())[:num_keys]
key_rects = create_key_rects(num_keys)


# Викликається, коли тумблер перемикають
def _on_toggle_random(value: bool):
    global use_random_sounds, generated_sounds
    use_random_sounds = bool(value)      # запам'ятовуємо стан тумблера

    if use_random_sounds:
        # ON: створюємо стільки звуків, скільки клавіш
        paths = generate_random_bank(GEN_DIR, len(KEYS))
        generated_sounds = {}
        # роздаємо звуки клавішам по порядку
        for key_name, path in zip(KEYS.keys(), paths):
            snd = mixer.Sound(path)            # завантажуємо файл
            snd.set_volume(current_volume)     # ставимо поточну гучність
            generated_sounds[key_name] = snd   # прив'язуємо до клавіші
    else:
        # OFF: повертаємось до своїх звуків
        generated_sounds = {}


# Викликається, коли змінюють повзунки в налаштуваннях
def apply_settings(volume: float, key_count: int):
    global current_volume, num_keys, keys_list, key_rects, pressed_keys
    current_volume = float(max(0.0, min(1.0, volume)))

    # гучність для своїх звуків
    for s in sounds.values():
        try:
            s.set_volume(current_volume)
        except Exception:
            pass

    # гучність для згенерованих звуків
    for s in generated_sounds.values():
        s.set_volume(current_volume)

    # кількість клавіш
    key_count = max(1, min(len(KEYS), int(key_count)))
    if key_count != num_keys:
        num_keys = key_count
        keys_list = list(KEYS.keys())[:num_keys]
        key_rects = create_key_rects(num_keys)
        pressed_keys = {i for i in pressed_keys if i < num_keys}


# Відкриває екран налаштувань
def open_settings():
    global screen_mode, settings_menu, random_toggle
    screen_mode = "settings"
    settings_menu = SettingsMenu(
        screen.get_rect(),
        initial_volume=current_volume,
        initial_keys=num_keys,
        min_keys=1,
        max_keys=len(KEYS),
        on_change=apply_settings,
        on_back=lambda: _back_to_main(),
    )

    # створюємо тумблер під повзунками
    r = screen.get_rect()
    random_toggle = ToggleSwitch(
        x=r.x + 200, y=r.y + 290, width=100, height=36,
        initial=use_random_sounds,          # тумблер пам'ятає попередній стан
        on_change=_on_toggle_random         # що викликати при кліку
    )


# Повертає на головний екран
def _back_to_main():
    global screen_mode, settings_menu
    screen_mode = "main"
    settings_menu = None


# Єдина функція програвання: вибирає, звідки брати звук
def _play_for_key_name(k: str):
    snd = None
    if use_random_sounds:
        snd = generated_sounds.get(k)   # ON — беремо згенерований звук
    if snd is None:
        snd = sounds.get(k)             # OFF — беремо свій звук
    if snd:
        snd.play()


# Програє звук за номером клавіші (для кліку мишкою)
def _play_for_index(i: int):
    if 0 <= i < len(keys_list):
        k = keys_list[i]
        _play_for_key_name(k)


SETTINGS_IDLE = transform.scale(
    image.load('assets/images/buttons/settings_unhover.png'), (50, 50)
)
SETTINGS_HOVER = transform.scale(
    image.load('assets/images/buttons/settings_hover.png'), (50, 50)
)

buttons = [
    Button(
        60, 20, 50, 50,
        "",
        open_settings,
        img_idle=SETTINGS_IDLE,
        img_hover=SETTINGS_HOVER
    )
]

running = True
while running:
    screen.fill(WHITE)
    if screen_mode == "settings" and settings_menu:
        settings_menu.draw(screen, my_font)
        # малюємо тумблер
        if random_toggle:
            random_toggle.draw(screen, my_font)
    else:
        for button in buttons:
            button.draw(screen, my_font)
        draw_keys(screen, key_rects, pressed_keys)

    display.flip()

    for e in event.get():
        if e.type == QUIT:
            running = False
        if screen_mode == "settings" and settings_menu:
            settings_menu.handle_event(e)
            # передаємо кліки тумблеру
            if random_toggle:
                random_toggle.handle_event(e)
            continue
        for button in buttons:
            button.handle_event(e)
        if e.type == KEYDOWN:
            k = key.name(e.key)
            if k in sounds and k in keys_list:
                _play_for_key_name(k)
                idx = keys_list.index(k)
                pressed_keys.add(idx)

        if e.type == KEYUP:
            k = key.name(e.key)
            if k in sounds and k in keys_list:
                idx = keys_list.index(k)
                if idx in pressed_keys:
                    pressed_keys.remove(idx)

        if e.type == MOUSEBUTTONDOWN:
            pos = e.pos
            for i, rect in enumerate(key_rects):
                if rect.collidepoint(pos):
                    _play_for_index(i)
                    pressed_keys.add(i)

        if e.type == MOUSEBUTTONUP:
            pos = e.pos
            for i, rect in enumerate(key_rects):
                if i in pressed_keys and rect.collidepoint(pos):
                    pressed_keys.remove(i)