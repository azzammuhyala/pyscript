from .bases import PysEditor
from ..bases import Pys
from ..buffer import PysFileBuffer
from ..highlight import PYGMENTS, PygmentsPyScriptStyle, PygmentsPyScriptLexer
from ..version import __version__

from time import monotonic

try:
    from prompt_toolkit.application import Application
    from prompt_toolkit.filters import Condition
    from prompt_toolkit.formatted_text import ANSI
    from prompt_toolkit.key_binding import KeyBindings
    from prompt_toolkit.layout import Layout, HSplit, Window, Float, FloatContainer
    from prompt_toolkit.layout.containers import ConditionalContainer
    from prompt_toolkit.layout.controls import FormattedTextControl
    from prompt_toolkit.layout.margins import Margin
    from prompt_toolkit.layout.processors import TabsProcessor
    from prompt_toolkit.lexers import PygmentsLexer
    from prompt_toolkit.output.color_depth import ColorDepth
    from prompt_toolkit.styles.pygments import style_from_pygments_cls
    from prompt_toolkit.utils import get_cwidth
    from prompt_toolkit.widgets import TextArea

    class PysScrollbar(Pys, Margin):

        def get_width(self, get_ui_content):
            return 1

        def create_margin(self, window_render_info, width, height):
            if height < 2:
                return [] if height < 1 else [('', '\u2195')]

            content_height = window_render_info.content_height
            window_height = window_render_info.window_height
            max_scroll = max(0, content_height - window_height)
            scroll = min(window_render_info.vertical_scroll, max_scroll)
            track_length = height - 2
            thumb_length = (
                track_length
                if max_scroll == 0 else
                max(1, round(track_length * window_height / content_height))
            )
            thumb_position = round((track_length - thumb_length) * scroll / max_scroll) if max_scroll else 0
            fragments = []

            for row in range(height):
                if row == 0:
                    char = '\u25b2'
                elif row == height - 1:
                    char = '\u25bc'
                elif thumb_position <= row - 1 < thumb_position + thumb_length:
                    char = '\u2588'
                else:
                    char = '\u2502'

                fragments.append(('', char))
                if row < height - 1:
                    fragments.append(('', '\n'))

            return fragments

    class PysTerminalEditor(PysEditor, Application):

        def __init__(
            self,
            file: PysFileBuffer,
            *,
            indent: int = 4,
            colored: bool = True,
            style: type | None = None
        ) -> None:

            PysEditor.__init__(self, file)

            show_exit_window = False
            last_time_input = 0.0

            on_edit = Condition(lambda: not show_exit_window)
            on_exit = Condition(lambda: show_exit_window)
            def on_change(*args, **kwargs):
                nonlocal last_time_input
                self.modified = True
                last_time_input = monotonic()

            text_other_kwargs = {}
            app_other_kwargs = {}

            if colored:
                if PYGMENTS:
                    text_other_kwargs.update({
                        'lexer': PygmentsLexer(PygmentsPyScriptLexer, sync_from_start=False)
                    })
                    app_other_kwargs.update({
                        'style': style_from_pygments_cls(PygmentsPyScriptStyle if style is None else style)
                    })

                def create_title():
                    columns = self.output.get_size().columns
                    indicator = ' \u25cf' if self.modified else ''
                    file = f'{self.filename}{indicator}'
                    title = f'  PyScript {__version__} - {file}  '
                    if get_cwidth(title) > columns:
                        title = file
                    return ANSI(f'\x1b[7m{title}{" " * max(0, columns - get_cwidth(title))}\x1b[0m')

                def create_line_prefix(line_number, wrap_count):
                    width = get_cwidth(str(text.document.line_count))
                    number = str(line_number + 1) if wrap_count == 0 else ''
                    is_current = line_number == text.document.cursor_position_row
                    return [(f'reverse{" bold" if is_current else ""}', f' {number:>{width}} ')]

            else:
                app_other_kwargs.update({'color_depth': ColorDepth.DEPTH_1_BIT})

                def create_title():
                    columns = self.output.get_size().columns
                    indicator = ' \u25cf' if self.modified else ''
                    file = f'{self.filename}{indicator}'
                    title = f'\u2588 PyScript {__version__} - {file} '
                    if get_cwidth(title) > columns:
                        title = f'{file} '
                    return title + '\u2588' * max(0, columns - get_cwidth(title))

                def create_line_prefix(line_number, wrap_count):
                    width = get_cwidth(str(text.document.line_count))
                    number = str(line_number + 1) if wrap_count == 0 else ''
                    line = '\u2502' if line_number == text.document.cursor_position_row else '\u2503'
                    return f' {number:>{width}} {line}'

            key_bindings = KeyBindings()
            close_window = Window(
                content=FormattedTextControl(
                    "\u250f" + "\u2501"*41 + "\u2513\n"
                    "\u2503File has been modified. Save before exit?\u2503\n"
                    "\u2503         (Y)es / (N)o / (C)ancel         \u2503\n"
                    "\u2517" + "\u2501"*41 + "\u251b"
                ),
                height=2,
                always_hide_cursor=True
            )
            text = TextArea(
                multiline=True,
                wrap_lines=Condition(lambda: self.get_config('wrap', True)),
                input_processors=[TabsProcessor(tabstop=indent, char1='\u2502', char2=' ')],
                get_line_prefix=create_line_prefix,
                **text_other_kwargs
            )

            @key_bindings.add('tab', filter=on_edit, eager=True)
            def _(event):
                text.buffer.insert_text('\t')

            @key_bindings.add('pageup', filter=on_edit, eager=True)
            def _(event):
                text.buffer.cursor_position = 0

            @key_bindings.add('pagedown', filter=on_edit, eager=True)
            def _(event):
                buffer = text.buffer
                buffer.cursor_position = len(buffer.text)

            @key_bindings.add('enter', filter=on_edit, eager=True)
            def _(event):
                if monotonic() - last_time_input < 0.03:
                    text.buffer.insert_text('\n')
                else:
                    buffer = text.buffer
                    line = buffer.document.current_line_before_cursor
                    buffer.insert_text('\n' + line[:len(line) - len(line.lstrip())])

            @key_bindings.add('s-tab', filter=on_edit, eager=True)
            def _(event):
                buffer = text.buffer
                document = buffer.document
                if document.char_before_cursor == '\t':
                    buffer.delete_before_cursor(1)
                elif document.current_line.startswith('\t'):
                    line_start = document.translate_row_col_to_index(document.cursor_position_row, 0)
                    old_position = buffer.cursor_position
                    buffer.cursor_position = line_start
                    buffer.delete(1)
                    buffer.cursor_position = max(line_start, old_position - 1)

            @key_bindings.add('c-w', filter=on_edit, eager=True)
            def _(event):
                self.set_config('wrap', not self.get_config('wrap', False))

            @key_bindings.add('c-y', filter=on_edit, eager=True)
            def _(event):
                text.buffer.redo()

            @key_bindings.add('c-z', filter=on_edit, eager=True)
            def _(event):
                text.buffer.undo()

            @key_bindings.add('c-s', filter=on_edit, eager=True)
            def _(event):
                self.save_file(text.buffer.text)

            @key_bindings.add('c-x', filter=on_edit, eager=True)
            @key_bindings.add('escape', filter=on_edit, eager=True)
            def _(event):
                nonlocal show_exit_window
                if self.modified:
                    show_exit_window = True
                    self.layout.focus(close_window)
                    self.output.bell()
                    self.output.flush()
                else:
                    self.save_config()
                    self.exit()

            @key_bindings.add('y', filter=on_exit)
            @key_bindings.add('Y', filter=on_exit)
            def _(event):
                nonlocal show_exit_window
                self.save_file(text.buffer.text)
                show_exit_window = False
                self.save_config()
                self.exit()

            @key_bindings.add('n', filter=on_exit)
            @key_bindings.add('N', filter=on_exit)
            def _(event):
                nonlocal show_exit_window
                show_exit_window = False
                self.save_config()
                self.exit()

            @key_bindings.add('c', filter=on_exit)
            @key_bindings.add('C', filter=on_exit)
            def _(event):
                nonlocal show_exit_window
                show_exit_window = False
                self.layout.focus(text)

            text.text = self.file.text
            text.buffer.on_text_changed.add_handler(on_change)
            text.window.right_margins.append(PysScrollbar())

            Application.__init__(
                self,
                layout=Layout(FloatContainer(
                    content=HSplit([
                        Window(content=FormattedTextControl(create_title), height=1),
                        text,
                    ]),
                    floats=[Float(
                        content=ConditionalContainer(content=close_window, filter=on_exit),
                        width=43,
                        height=4,
                    )]
                )),
                key_bindings=key_bindings,
                full_screen=True,
                mouse_support=True,
                paste_mode=True,
                **app_other_kwargs
            )

        def run(self) -> None:
            PysEditor.run(self)
            Application.run(self)

    TERMINAL_SUPPORT = True

except BaseException as e:
    _error = e

    class PysTerminalEditor(PysEditor):
        def __new__(cls, *args, **kwargs):
            raise ImportError(f"cannot import module prompt_toolkit: {_error}") from _error

    TERMINAL_SUPPORT = False