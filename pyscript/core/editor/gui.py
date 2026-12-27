from .bases import PysEditor
from ..buffer import PysFileBuffer
from ..constants import ICON_PATH
from ..highlight import PYGMENTS, PygmentsPyScriptStyle, PygmentsPyScriptLexer
from ..utils.generic import boundary
from ..version import __version__

try:
    from tkinter import Canvas, PhotoImage, Scrollbar, Text, Tk
    from tkinter.font import Font, families
    from tkinter.messagebox import askyesnocancel

    MONO_FALLBACKS = (
        'Fira Code',
        'Cascadia Code', 'SF Mono', 'Ubuntu Mono', 'Liberation Mono',
        'Consolas', 'Menlo', 'DejaVu Sans Mono',
        'Courier New', 'Lucida Console', 'Monaco', 'Andale Mono',
        'Courier', 'Terminal'
    )

    class PysGUIEditor(PysEditor, Tk):

        def __init__(
            self,
            file: PysFileBuffer,
            *,
            indent: int = 4,
            colored: bool = True,
            style: type | None = None
        ) -> None:

            PysEditor.__init__(self, file)
            Tk.__init__(self)

            def update_tab_size():
                text.configure(tabs=(font.measure(' ' * indent),))

            def on_save(event=None):
                self.save_file(text.get('1.0', 'end-1c'))
                update()
                return 'break'

            def on_close():
                if self.modified:
                    answer = askyesnocancel('Unsaved changes', 'File has been modified. Save before exit?')
                    if answer is None:
                        return
                    elif answer:
                        on_save()
                self.save_config()
                self.destroy()

            def on_configure(event):
                if event.widget == self:
                    zoomed = self.wm_state() == 'zoomed'
                    self.set_config('zoom', zoomed)
                    if not zoomed:
                        self.set_config('gui-geometry', f'{event.width}x{event.height}+{event.x}+{event.y}')

            def on_modified(event=None):
                if text.edit_modified():
                    self.modified = True
                    update()
                    refresh_line_numbers()
                    text.edit_modified(False)

            def on_change_font(value):
                def wrapper(event=None):
                    size = boundary(font.cget('size') + value, 1, 127)
                    font.config(size=size)
                    update_tab_size()
                    refresh_line_numbers()
                    self.set_config('gui-font-size', size)
                    return 'break'
                return wrapper

            def on_toggle_wrap(event=None):
                wrapped = text.cget('wrap') != 'char'
                text.configure(wrap='char' if wrapped else 'none')
                refresh_line_numbers()
                self.set_config('wrap', wrapped)
                return 'break'

            def on_page_up(event=None):
                text.mark_set('insert', '1.0')
                text.see('insert')
                return 'break'

            def on_page_down(event=None):
                text.mark_set('insert', 'end-1c')
                text.see('insert')
                return 'break'

            def on_dedent(event=None):
                if text.get('insert-1c', 'insert') == '\t':
                    text.delete('insert-1c', 'insert')
                elif text.get('insert linestart', 'insert linestart +1c') == '\t':
                    text.delete('insert linestart', 'insert linestart +1c')
                refresh_line_numbers()
                return 'break'

            def on_enter(event=None):
                if text.tag_ranges('sel'):
                    text.delete('sel.first', 'sel.last')
                line = text.get('insert linestart', 'insert lineend')
                text.insert('insert', '\n' + line[:len(line) - len(line.lstrip())])
                text.see('insert')
                return 'break'

            def draw_line_numbers():
                nonlocal line_job
                line_job = None

                bold = (font.cget('family'), font.cget('size'), 'bold')
                digits = len(text.index('end-1c').split('.')[0])
                padding = font.measure(' ')
                width = font.measure('0' * digits) + padding * 2

                line_numbers.delete('all')
                line_numbers.configure(width=width, bg='#1f1f1f')

                current = text.index('insert').split('.')[0]
                index = text.index('@0,0')
                previous = None

                while True:
                    info = text.dlineinfo(index)
                    if info is None:
                        break

                    number = index.split('.')[0]
                    if number == previous:
                        break

                    line_numbers.create_text(
                        width - padding, info[1],
                        anchor='ne',
                        text=number,
                        font=bold if number == current else font,
                        fill='#ffffff'
                    )

                    previous = number
                    index = text.index(f'{index} +1 lines')

            def refresh_line_numbers(event=None):
                nonlocal line_job
                if line_job is None:
                    line_job = self.after_idle(draw_line_numbers)

            def on_scroll(first, last):
                scrollbar.set(first, last)
                refresh_line_numbers()

            installed = frozenset(families())
            for font_name in MONO_FALLBACKS:
                if font_name in installed:
                    break
            else:
                font_name = 'monospace'

            line_job = None
            font = Font(family=font_name, size=boundary(self.get_config('gui-font-size', 10), 1, 127))
            scrollbar = Scrollbar(self)
            line_numbers = Canvas(self, width=0, highlightthickness=0, bd=0)
            text = Text(
                self,
                undo=True,
                width=120,
                font=font,
                wrap='char' if self.get_config('wrap', True) else 'none',
                bg='#000000', fg='#ffffff',
                insertbackground='white',
                yscrollcommand=on_scroll
            )

            update_tab_size()

            scrollbar.pack_configure(side='right', fill='y')
            scrollbar.configure(command=text.yview)

            line_numbers.pack_configure(side='left', fill='y')

            text.pack_configure(side='left', expand=True, fill='both')
            text.insert('1.0', self.file.text)
            text.edit_modified(False)
            text.bind('<<Modified>>', on_modified)
            text.bind('<Return>', on_enter)
            text.bind('<Control-j>', on_enter)
            text.bind('<Shift-Tab>', on_dedent)
            text.bind('<ISO_Left_Tab>', on_dedent)
            text.bind('<Prior>', on_page_up)
            text.bind('<Next>', on_page_down)
            text.bind('<KeyRelease>', refresh_line_numbers)
            text.bind('<ButtonRelease-1>', refresh_line_numbers)
            text.bind('<Configure>', refresh_line_numbers)

            self.bind('<Configure>', on_configure)
            self.bind_all('<Control-S>', on_save)
            self.bind_all('<Control-s>', on_save)
            self.bind_all('<Control-W>', on_toggle_wrap)
            self.bind_all('<Control-w>', on_toggle_wrap)
            self.bind_all('<Control-minus>', on_change_font(-1))
            self.bind_all('<Control-underscore>', on_change_font(-5))
            self.bind_all('<Control-equal>', on_change_font(1))
            self.bind_all('<Control-plus>', on_change_font(5))

            try:
                self.wm_iconphoto(True, PhotoImage(file=ICON_PATH))
            except:
                pass

            if self.get_config('zoom', False):
                self.wm_state('zoomed')

            self.wm_geometry(self.get_config(
                'gui-geometry',
                f'500x500+{self.winfo_screenwidth() // 2 - 250}+{self.winfo_screenheight() // 2 - 250}'
            ))

            self.wm_minsize(250, 200)
            self.wm_protocol('WM_DELETE_WINDOW', on_close)

            if PYGMENTS and colored:
                from pygments.token import Error

                lexer = PygmentsPyScriptLexer(stripnl=False, stripall=False, ensurenl=False)
                refresh_job = None
                configured_tags = set()

                for token, style in (PygmentsPyScriptStyle if style is None else style).list_styles():
                    color = style['color']
                    if color:
                        configured_tags.add(token)
                        text.tag_configure(repr(token), foreground=f'#{color}')

                def get_tag(tag):
                    for token in reversed(tag.split()):
                        if token in configured_tags:
                            return repr(token)
                    return repr(Error)

                def refresh_highlight():
                    nonlocal refresh_job

                    refresh_job = None
                    index = '1.0'

                    text_tag_add = text.tag_add
                    text_tag_remove = text.tag_remove
                    text_index = text.index
                    get_length = len

                    for tag in text.tag_names():
                        if tag != 'sel':
                            text_tag_remove(tag, '1.0', 'end-1c')

                    for type, value in lexer.get_tokens(text.get('1.0', 'end-1c')):
                        end_index = text_index(f'{index} + {get_length(value)} chars')
                        text_tag_add(get_tag(type), index, end_index)
                        index = end_index

                def update():
                    nonlocal refresh_job
                    indicator = ' \u25cf' if self.modified else ''
                    self.wm_title(f'PyScript {__version__} - {self.filename}{indicator}')
                    if refresh_job is not None:
                        self.after_cancel(refresh_job)
                    refresh_job = self.after(1000, refresh_highlight)

            else:
                def update():
                    indicator = ' \u25cf' if self.modified else ''
                    self.wm_title(f'PyScript {__version__} - {self.filename}{indicator}')

            update()
            refresh_line_numbers()

        def run(self) -> None:
            PysEditor.run(self)
            Tk.mainloop(self)

    GUI_SUPPORT = True

except BaseException as e:
    _error = e

    class PysGUIEditor(PysEditor):
        def __new__(cls, *args, **kwargs):
            raise ImportError(
                "cannot import module tkinter. Did you forgot install separate tkinter module or "
                f"not check the option for tkinter during python installation?: {_error}"
            ) from _error

    GUI_SUPPORT = False