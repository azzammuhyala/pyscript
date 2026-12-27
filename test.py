import contextlib
import pyperclip
import datetime
import pyscript
import keyboard
import pynput
import time

fpstimer = pyscript.pys_require('fpstimer>fpstimer')
formatter = pyscript.core.highlight.PysHighlightFormatter(
    pyscript.HLFMT_HTML.content_block,
    lambda position, type: f'<span class="c-{type if type in pyscript.core.mapping.HIGHLIGHT_MAP else "default"}">',
    pyscript.HLFMT_HTML.close_block,
)

def on_click(x, y, button, pressed):
    if not (pressed and button == pynput.mouse.Button.middle):
        return
    keyboard.send('ctrl+x')
    time.sleep(0.1)
    pyperclip.copy(f'<div class="pys-code"><pre>{pyscript.pys_highlight(pyperclip.paste(), formatter)}</pre></div>')
    time.sleep(0.1)
    keyboard.send('ctrl+v')
    print(f'[CONVERTED] At {datetime.datetime.now():%H:%M:%S}')

with contextlib.suppress(KeyboardInterrupt), pynput.mouse.Listener(on_click=on_click) as listener:
    print('[READY] Press the middle mouse button to convert.')
    while True:
        fpstimer.tick(24)

print('[FINISHED]')