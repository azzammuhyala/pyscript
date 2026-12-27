from collections.abc import Iterable
from functools import reduce, lru_cache
from html.parser import HTMLParser
from operator import or_

from .generic import get_sequence, dfrozen

DEFAULT = 0
REVERSE = BACKGROUND = 1 << 0
BOLD = 1 << 1
FAINT = 1 << 2
ITALIC = 1 << 3
UNDERLINE = 1 << 4
BLINK = 1 << 5
RAPIDBLINK = 1 << 6
STRIKETHROUGH = 1 << 7
DOUBLEUNDERLINE = 1 << 8

FLAG_NAMES_MAP = dfrozen({
    'DEFAULT': DEFAULT,
    'REVERSE': REVERSE,
    'BACKGROUND': BACKGROUND,
    'BOLD': BOLD,
    'FAINT': FAINT,
    'ITALIC': ITALIC,
    'UNDERLINE': UNDERLINE,
    'BLINK': BLINK,
    'RAPIDBLINK': RAPIDBLINK,
    'STRIKETHROUGH': STRIKETHROUGH,
    'DOUBLEUNDERLINE': DOUBLEUNDERLINE
})

ANSI_NAMES_MAP = dfrozen({
    'reset': 0,
    'black': 30,
    'red': 31,
    'green': 32,
    'yellow': 33,
    'blue': 34,
    'magenta': 35,
    'cyan': 36,
    'white': 37,
    'gray': 90,
    'bright-black': 90,
    'bright-red': 91,
    'bright-green': 92,
    'bright-yellow': 93,
    'bright-blue': 94,
    'bright-magenta': 95,
    'bright-cyan': 96,
    'bright-white': 97
})

STYLE_CODES_MAP = dfrozen({
    BOLD: '1',
    FAINT: '2',
    ITALIC: '3',
    UNDERLINE: '4',
    BLINK: '5',
    RAPIDBLINK: '6',
    STRIKETHROUGH: '9',
    DOUBLEUNDERLINE: '21'
})

@lru_cache(maxsize=1024)
def acolor(*args, style: int | str = DEFAULT) -> str:
    match len(args):
        case 0:
            arg = None
        case 1:
            arg, = args
        case 2:
            if style != DEFAULT:
                raise TypeError("acolor() got multiple values for argument 'style'")
            arg, style = args
        case _:
            arg = args

    if isinstance(style, str):
        style = reduce(or_, (
            FLAG_NAMES_MAP[style.upper()]
            for style in style.replace(',', ' ').replace('|', ' ').split()
        ))

    styles = ';'.join((code for flag, code in STYLE_CODES_MAP.items() if style & flag))
    if arg is None:
        return f'\x1b[{styles}m' if styles else ''

    offset = 10 if style & REVERSE else 0

    if isinstance(arg, str):
        arg = arg.strip().lower()
        if arg.startswith('#'):
            arg = arg.removeprefix('#')
            length = len(arg)
            if length == 3:
                arg = [int(channel * 2, 16) for channel in arg]
            elif length == 6:
                arg = [int(arg[i:i+2], 16) for i in range(0, 6, 2)]
        else:
            color = arg.replace(' ', '-').replace('_', '-')
            if color in ANSI_NAMES_MAP:
                if styles: styles += ';'
                return f'\x1b[{styles}{ANSI_NAMES_MAP[color] + offset}m'
            arg = arg.replace(',', ' ').split()

    if isinstance(arg, Iterable):
        color = tuple(map(int, arg))
        if len(color) == 3 and all(0 <= c <= 255 for c in color):
            styles = f'\x1b[{styles}m' if styles else ''
            return f'{styles}\x1b[{38 + offset};2;{";".join(map(str, color))}m'

    raise TypeError("acolor(): the argument is invalid for ansi color")

SPECIAL_TAGS = dfrozen({
    'b': acolor(style=BOLD),
    'i': acolor(style=ITALIC),
    'u': acolor(style=UNDERLINE),
    's': acolor(style=STRIKETHROUGH),
    'em': acolor(style=ITALIC),
    'mark': acolor('yellow', REVERSE),
    'blink': acolor(style=BLINK),
    'strong': acolor(style=BOLD),
    'del': acolor(style=STRIKETHROUGH),
    'ins': acolor(style=UNDERLINE)
})

class AnsiHTMLParser(HTMLParser):

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.result = ''
        self.stack = []

    def _get_last_stack(self) -> str:
        return get_sequence(self.stack, -1, ('', '\x1b[0m'))[1]

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attrs = dict(attrs)

        if tag in ANSI_NAMES_MAP:
            color = acolor(tag, attrs.get('style', DEFAULT))
        elif tag in SPECIAL_TAGS:
            color = SPECIAL_TAGS[tag]
        elif tag == 'ansi':
            color = acolor(attrs.get('color'), attrs.get('style', DEFAULT))
        elif tag == 'a':
            color = None
            self.result += f'\x1b]8;;{attrs.get("href")}\x1b\\'
        elif tag == 'p':
            color = None
        elif tag == 'br':
            self.result += '\n'
            return
        else:
            raise ValueError(f"unknown start-tag: {tag}")

        if tag not in 'ap' and self._get_last_stack() != color:
            self.result += color

        self.stack.append((tag, color))

    def handle_endtag(self, tag: str) -> None:
        if not (tag in ANSI_NAMES_MAP or tag in SPECIAL_TAGS or tag in ('ansi', 'a', 'p')):
            raise ValueError(f"unknown end-tag: {tag}")
        elif not self.stack or tag != self.stack[-1][0]:
            raise SyntaxError("unmatch end-tag")

        _, color = self.stack.pop()
        last = self._get_last_stack()

        if tag == 'a':
            self.result += '\x1b]8;;\x1b\\'
        elif tag != 'p' and color and color != last:
            self.result += '\x1b[0m'
            if self.stack:
                self.result += last

    def handle_data(self, data: str) -> None:
        self.result += data

    def get_output(self) -> str:
        if self.stack:
            raise SyntaxError("unmatch tag got EOF")
        return self.result

def ahtml(string: str) -> str:
    parser = AnsiHTMLParser()
    parser.feed(string)
    parser.close()
    return parser.get_output()

__all__ = (
    'DEFAULT',
    'REVERSE',
    'BACKGROUND',
    'BOLD',
    'FAINT',
    'ITALIC',
    'UNDERLINE',
    'BLINK',
    'RAPIDBLINK',
    'STRIKETHROUGH',
    'DOUBLEUNDERLINE',
    'AnsiHTMLParser',
    'acolor',
    'ahtml'
)