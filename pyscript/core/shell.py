from .bases import Pys
from .cache import pys_sys
from .constants import GLOBAL_HISTORY_PATH, ENV_PYSCRIPT_HISTORY_PATH, ENV_PYSCRIPT_HISTORY_LIMIT
from .exceptions import PysSignal
from .mapping import BRACKETS_MAP
from .utils.debug import pys_print, print_traceback
from .utils.decorators import singleton
from .utils.generic import try_import, get_environ
from .utils.path import normpath

from time import monotonic
from typing import Literal

import sys

class PysIncompleteHandler(Pys):

    def __init__(self) -> None:
        self._brackets_stack = []
        self.reset()

    def reset(self) -> None:
        self._brackets_stack.clear()
        self._in_string = False
        self._in_decorator = False
        self._is_triple_string = False
        self._line_continuation = False
        self._must_break = False
        self._string_prefix = ''
        self.text = ''

    def _is_multiline(self) -> bool:
        return not self._must_break and (
            len(self._brackets_stack) > 0 or
            self._line_continuation or
            self._is_triple_string or
            self._in_decorator
        )

    def _process_line(self, text: str) -> None:
        self._in_decorator = False
        self._line_continuation = False

        is_space = True
        index = 0

        while index < len(text):
            character = text[index]

            if character == '\\':
                index += 1
                character = text[index:index+1]

                if character == '':
                    self._line_continuation = True
                    break
                elif not self._in_string:
                    self._must_break = True
                    break

            elif character in '\'"':
                bind_3 = text[index:index+3]

                if self._is_triple_string:
                    if self._string_prefix * 3 == bind_3:
                        self._in_string = False
                        self._is_triple_string = False
                        index += 2

                else:
                    if not self._in_string and bind_3 in ("'''", '"""'):
                        self._is_triple_string = True
                        index += 2

                    if self._in_string:
                        if self._string_prefix == character:
                            self._in_string = False
                    else:
                        self._string_prefix = character
                        self._in_string = True

            if not self._in_string:

                if character == '#':
                    break

                elif character == '$':
                    index += 1
                    while index < len(text) and (character := text[index]).isspace():
                        index += 1
                    if not character.isidentifier():
                        self._must_break = True
                        break

                elif is_space and character == '@':
                    self._in_decorator = True
                    index += 1
                    continue

                elif character in '([{':
                    self._brackets_stack.append(ord(character))

                elif character in ')]}':
                    self._must_break = (
                        BRACKETS_MAP[self._brackets_stack.pop()] != ord(character)
                        if self._brackets_stack else
                        True
                    )
                    if self._must_break:
                        break

                elif character == '`':
                    self._must_break = True
                    break

                if is_space and not character.isspace():
                    is_space = False

            index += 1

        if self._in_decorator and is_space:
            self._in_decorator = False
        if self._in_string and not (self._line_continuation or self._is_triple_string):
            self._must_break = True

        if self._is_multiline():
            self.text += text + '\n'
        else:
            self.text += text

class PysLineShell(PysIncompleteHandler):

    def __init__(self, ps1: str = '>>> ', ps2: str = '... ', *args, **kwargs) -> None:
        super().__init__()
        self.ps1 = ps1
        self.ps2 = ps2

        try_import('readline')

    def _process_command(self, text: str) -> Literal[-1, 0, 1] | None:
        if text == '/exit':
            return 0

        elif text == '/clean':
            return 1

        elif text == '/clear':
            try:
                pys_sys.clearhook()
            except:
                try:
                    exc_type, exc_value, exc_tb = sys.exc_info()
                    pys_print('An exception occurred while calling sys.clearhook function:', file=sys.stderr)
                    if exc_type is PysSignal and (exc_tb := exc_value.result.error) is not None:
                        print_traceback(None, None, exc_tb)
                    else:
                        sys.excepthook(exc_type, exc_value, exc_tb)
                except:
                    pass
            return -1

    def prompt(self) -> Literal[0]:
        return 0

class PysClassicLineShell(PysLineShell):

    def prompt(self) -> str | Literal[0, 1]:
        multiline = False
        self.reset()

        try:

            while True:

                try:

                    if multiline:
                        text = input(self.ps2)
                    else:
                        text = input(self.ps1)
                        code = self._process_command(text)
                        if code is not None:
                            if code == -1:
                                continue
                            return code

                except (OSError, ValueError):
                    return 0

                except (MemoryError, UnicodeDecodeError):
                    self.reset()
                    pys_print("InputError", file=sys.stderr)
                    continue

                self._process_line(text)

                if self._is_multiline():
                    multiline = True
                else:
                    return self.text

        finally:
            self.reset()

try:
    from prompt_toolkit.formatted_text import ANSI
    from prompt_toolkit.history import History
    from prompt_toolkit.key_binding import KeyBindings
    from prompt_toolkit.layout.processors import TabsProcessor
    from prompt_toolkit.lexers import PygmentsLexer
    from prompt_toolkit.output.color_depth import ColorDepth
    from prompt_toolkit.shortcuts.prompt import PromptSession
    from prompt_toolkit.styles.pygments import style_from_pygments_cls

    HISTORY_PATH = get_environ(ENV_PYSCRIPT_HISTORY_PATH, GLOBAL_HISTORY_PATH)
    if HISTORY_PATH and HISTORY_PATH != '<none>':
        HISTORY_PATH = normpath(HISTORY_PATH)
        USE_FILE_HISTORY = True
    else:
        HISTORY_PATH = '<none>'
        USE_FILE_HISTORY = False

    try:
        HISTORY_LIMIT = max(int(get_environ(ENV_PYSCRIPT_HISTORY_LIMIT, '1024')), -1)
    except:
        HISTORY_LIMIT = 1024

    # history list saved on `_loaded_strings`
    @singleton
    class PysInMemoryHistory(Pys, History):

        def load_history_strings(self) -> list:
            return []

        def store_string(self, string: str) -> None:
            pass

    # assume that `_loaded_strings` and the file contents have the same history list
    @singleton
    class PysFileHistory(Pys, History):

        def __new__(cls) -> 'PysFileHistory':
            if not USE_FILE_HISTORY:
                raise NotImplementedError
            return super().__new__(cls)

        def _write_history_safely(self, mode: str, function: str, *args) -> None:
            try:
                with open(HISTORY_PATH, mode, encoding=pys_sys.encoding) as file:
                    getattr(file, function)(*args)
            except:
                pass

        def _manage_history_capacity(self, strings: list[str]) -> None:
            del strings[HISTORY_LIMIT:]
            self._write_history_safely('w', 'writelines', (f'\x1e{line}\n' for line in reversed(strings)))

        def load_history_strings(self) -> list[str]:
            if HISTORY_LIMIT == 0:
                self._write_history_safely('w', 'write', '')
                return []

            strings = []
            lines = []

            def add_to_string():
                if not lines:
                    return
                strings.insert(0, '\n'.join(lines))
                lines.clear()

            try:
                with open(HISTORY_PATH, 'r', encoding=pys_sys.encoding) as file:
                    for line in file:
                        line = line[:-1]
                        if line.startswith('\x1e'):
                            add_to_string()
                            line = line[1:]
                        lines.append(line)
                    add_to_string()

                if 0 < HISTORY_LIMIT < len(strings):
                    self._manage_history_capacity(strings)

            except:
                return []

            else:
                return strings

        # this function is called within `append_string()` which adds a new string or history entry to `_loaded_strings`
        # before invoking this function
        def store_string(self, string: str) -> None:
            if HISTORY_LIMIT == 0:
                self._loaded_strings.clear()
            elif HISTORY_LIMIT < 0 or len(self._loaded_strings) <= HISTORY_LIMIT:
                self._write_history_safely('a', 'write', f'\x1e{string}\n')
            else:
                self._manage_history_capacity(self._loaded_strings)

    def get_history() -> PysFileHistory | PysInMemoryHistory:
        return PysFileHistory() if USE_FILE_HISTORY else PysInMemoryHistory()

    class PysPromptToolkitLineShell(PysLineShell, PromptSession):

        def __init__(
            self,
            ps1: str = '>>> ',
            ps2: str = '... ',
            indent: int = 4,
            colored: bool = True,
            style: type | None = None
        ) -> None:
            self._colored = colored
            PysLineShell.__init__(self, ps1, ps2)

            last_time_input = 0.0
            key_bindings = KeyBindings()

            def on_change(*args, **kwargs):
                nonlocal last_time_input
                last_time_input = monotonic()

            def newline_with_indent():
                if monotonic() - last_time_input < 0.03:
                    self.default_buffer.insert_text('\n')
                else:
                    buffer = self.default_buffer
                    line = buffer.document.current_line_before_cursor
                    buffer.insert_text('\n' + line[:len(line) - len(line.lstrip())])

            @key_bindings.add('tab', eager=True)
            def _(event):
                self.default_buffer.insert_text('\t')

            @key_bindings.add('s-tab', eager=True)
            def _(event):
                buffer = self.default_buffer
                document = buffer.document

                if document.char_before_cursor == '\t':
                    buffer.delete_before_cursor(1)
                    return

                elif document.current_line.startswith('\t'):
                    line_start = document.translate_row_col_to_index(document.cursor_position_row, 0)
                    old_position = buffer.cursor_position
                    buffer.cursor_position = line_start
                    buffer.delete(1)
                    buffer.cursor_position = max(line_start, old_position - 1)

            @key_bindings.add('c-n', eager=True)
            def _(event):
                newline_with_indent()

            @key_bindings.add('pageup', eager=True)
            def _(event):
                self.default_buffer.cursor_position = 0

            @key_bindings.add('pagedown', eager=True)
            def _(event):
                buffer = self.default_buffer
                buffer.cursor_position = len(buffer.text)

            @key_bindings.add('enter', eager=True)
            def _(event):
                buffer = self.default_buffer
                document = buffer.document

                self.reset()

                # Ctrl + Z
                if document.current_line_before_cursor.startswith('\x1a'):
                    self.app.exit(exception=EOFError)
                    return

                is_multiline = self._is_multiline
                process_line = self._process_line
                row = document.cursor_position_row
                should_process_lines = True

                for i, line in enumerate((buffer.text + '\n').splitlines()):
                    process_line(line)
                    if self._must_break:
                        buffer.validate_and_handle()
                        return
                    if i == row and is_multiline():
                        should_process_lines = False

                if should_process_lines and not is_multiline():
                    buffer.validate_and_handle()
                    return

                newline_with_indent()

            prompt_session_kwargs = {}

            if self._colored:
                # circular import problem solved
                from .highlight import PYGMENTS, PygmentsPyScriptStyle, PygmentsPyScriptShellLexer

                if PYGMENTS:
                    try:
                        prompt_session_kwargs.update({
                            'lexer': PygmentsLexer(PygmentsPyScriptShellLexer, sync_from_start=False),
                            'style': style_from_pygments_cls(PygmentsPyScriptStyle if style is None else style)
                        })
                    except:
                        pass

            else:
                prompt_session_kwargs.update({'color_depth': ColorDepth.DEPTH_1_BIT})

            PromptSession.__init__(
                self,
                input_processors=[TabsProcessor(tabstop=indent, char1='\u2502', char2=' ')],
                key_bindings=key_bindings,
                prompt_continuation=lambda width, line_number, is_soft_wrap: self._ps2,
                history=get_history(),
                **prompt_session_kwargs
            )

            self.default_buffer.on_text_changed.add_handler(on_change)

        def prompt(self) -> str | Literal[0, 1]:
            self.reset()

            try:

                while True:

                    try:
                        text = PromptSession.prompt(self, self._ps1)

                        if '\n' not in text:
                            code = self._process_command(text)
                            if code is not None:
                                if code == -1:
                                    continue
                                return code

                        return text

                    except (OSError, ValueError):
                        return 0

                    except (MemoryError, UnicodeDecodeError):
                        self.reset()
                        pys_print("InputError", file=sys.stderr)

            finally:
                self.reset()

        @property
        def ps1(self) -> str:
            return self._ps1.value if self._colored else self._ps1

        @ps1.setter
        def ps1(self, value: str) -> None:
            self._ps1 = ANSI(value) if self._colored else value

        @property
        def ps2(self) -> str:
            return self._ps2.value if self._colored else self._ps2

        @ps2.setter
        def ps2(self, value: str) -> None:
            self._ps2 = ANSI(value) if self._colored else value

    ADVANCE_LINE_SHELL_SUPPORT = True

except BaseException as e:
    _error = e

    class PysPromptToolkitLineShell(PysLineShell):
        def __new__(cls, *args, **kwargs):
            raise ImportError(f"cannot import module prompt_toolkit: {_error}") from _error

    ADVANCE_LINE_SHELL_SUPPORT = False