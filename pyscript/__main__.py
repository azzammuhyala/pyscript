from .core.buffer import PysFileBuffer
from .core.cache import pys_sys, undefined
from .core.constants import (
    ENV_PYSCRIPT_NO_COLOR_PROMPT, ENV_PYSCRIPT_CLASSIC_LINE_SHELL, DEFAULT, NO_COLOR, NO_WARNING, DEBUG,
    DONT_SHOW_BANNER_ON_SHELL, CLASSIC_LINE_SHELL, NO_COLOR_PROMPT, NOTEBOOK
)
from .core import editor
from .core.highlight import (
    PYGMENTS, HLFMT_HTML, HLFMT_ANSI, HLFMT_BBCODE, HLFMT_LATEX, pys_highlight, PygmentsPyScriptStyle,
    PygmentsPyScriptLexer
)
from .core.runner import _namespace_to_symbol_table, pys_runner, pys_shell
from .core.utils.debug import pys_print
from .core.utils.generic import can_colorize, is_environ, is_object_of, USE_NOTEBOOK
from .core.utils.module import find_module_path, remove_python_path
from .core.utils.path import getcwd, base, normpath
from .core.utils.string import join
from .core.version import __version__

if PYGMENTS:
    from pygments import highlight
    from pygments.formatters import get_formatter_by_name
    from pygments.styles import get_style_by_name

from argparse import OPTIONAL, REMAINDER, ArgumentParser
from re import compile as compile_regex

import sys

COLORIZE = can_colorize()
EDITORS = tuple(editor for editor in editor.__all__ if editor != 'bases')
BUILTIN_FORMATER_HIGHLIGHT_MAP = {
    'html': HLFMT_HTML,
    'ansi': HLFMT_ANSI,
    'bbcode': HLFMT_BBCODE,
    'latex': HLFMT_LATEX
}

arguments_requiring_argv = {'-c', '--command', '-m', '--module'}
arguments_requiring_value = {'-e', '--editor', '-l', '--highlight', '-r', '--py-recursion'}

parser = ArgumentParser(
    prog=f'{base(sys.executable)} -m pyscript',
    description=f'PyScript Launcher for Python Version {".".join(map(str, sys.version_info))}'
)

parser.add_argument(
    '-b', '--notebook',
    action='store_true',
    help="combination of -k and -p flags, suitable for notebook platforms such as IPython, Jupyter, Google Colab, etc"
)

parser.add_argument(
    '-c', '--command',
    type=str,
    default=None,
    metavar='CODE',
    help="execute program from a string argument",
)

parser.add_argument(
    '-d', '-O', '--debug',
    action='store_true',
    help="set a debug flag, this will ignore assert statement (check the flag is active with the __debug__ keyword)."
)

parser.add_argument(
    '-e', '--editor',
    choices=EDITORS,
    default=None,
    help="open the editor panel from a 'file'",
)

parser.add_argument(
    '-i', '--inspect',
    action='store_true',
    help="inspect interactively after running a code",
)

parser.add_argument(
    '-k', '--classic-line-shell',
    action='store_true',
    help="use a classic command line shell"
)

parser.add_argument(
    '-l', '--highlight',
    type=str,
    default=None,
    metavar='FORMAT_NAME',
    help="generate a highlight code from a 'file' then print the code" + (
         " (add prefix '!' for pygments that defined in pygments.formatters.get_formatter_by_name)" if PYGMENTS else ""
    )
)

if PYGMENTS:
    parser.add_argument(
        '-ls', '--highlight-style',
        type=str,
        default=None,
        metavar='STYLE_NAME',
        help="style for highlight which affects the styling of the shell, editor, and code highlighting "
             "(only for pygments lexer that defined in pygments.styles.get_style_by_name)"
    )

    parser.add_argument(
        '-lf', '--highlight-full',
        action='store_true',
        help="pygments full formatter for self contained document"
    )

parser.add_argument(
    '-m', '--module',
    type=str,
    default=None,
    metavar='MODULE_NAME',
    help="run library module as a script"
)

parser.add_argument(
    '-n', '--no-color',
    action='store_true',
    help="suppress colored output"
)

parser.add_argument(
    '-p', '--no-color-prompt',
    action='store_true',
    help="suppress colored prompt output (like >>> and ...)"
)

parser.add_argument(
    '-r', '--py-recursion',
    type=int,
    default=None,
    metavar='NUMBER',
    help="set a Python recursion limit"
)

parser.add_argument(
    '-s', '--indent', '--tabsize',
    type=int,
    default=None,
    dest='indent',
    metavar='NUMBER',
    help="set a indent or tabs size"
)

parser.add_argument(
    '-t', '--terminal',
    action='store_true',
    help=f"configure terminal encoding to {pys_sys.encoding} and enable ANSI escape code processing on Windows"
)

parser.add_argument(
    '-w', '--no-warning',
    action='store_true',
    help="disabled warning (especially syntax warnings)"
)

parser.add_argument(
    '-q',
    action='store_true',
    help="don't print version and copyright messages on interactive startup"
)

parser.add_argument(
    '-v', '-V', '--version',
    action='version',
    version=f"PyScript {__version__}",
)

parser.add_argument(
    '-P',
    action='store_true',
    help="don't prepend a potentially unsafe path to sys.path (python sys.path)"
)

parser.add_argument(
    'file',
    type=str,
    nargs=OPTIONAL,
    default=None,
    help="file path to be executed"
)

parser.add_argument(
    'arg',
    nargs=REMAINDER,
    help="remaining arguments stored in pys_sys.argv (pyscript sys.argv)"
)

def argument_error(argument, message):
    message = f'{type(message).__name__}: {message}' if is_object_of(message, BaseException) else str(message)
    parser.exit(2, f"{parser.prog}: error: argument {argument}: {message}\n")

argv = sys.argv[1:]
argc = len(argv)
index = 0
arg_index = -1
parser_color = COLORIZE

while index < argc:
    arg = argv[index]

    if not arg.startswith('-') or arg == '--':
        break
    elif arg in arguments_requiring_argv:
        arg_index = index + 2
        break
    elif arg in ('-n', '--no-color'):
        parser_color = False

    index += 1
    if arg in arguments_requiring_value:
        index += 1

if sys.version_info >= (3, 14):
    parser.color = parser_color
    parser.suggest_on_error = True

if arg_index == -1:
    args = parser.parse_args(argv)
    arg = args.arg
else:
    args = parser.parse_args(argv[:arg_index])
    arg = argv[arg_index:]

if args.terminal:

    for fd in (sys.stdout, sys.stderr, sys.stdin):
        try:
            fd.reconfigure(encoding=pys_sys.encoding)
        except:
            continue

    if sys.platform == 'win32':
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            for i in (-11, -12, -10):
                try:
                    kernel32.SetConsoleMode(kernel32.GetStdHandle(i), 7)
                except:
                    continue
        except:
            pass

if args.file is None:
    if args.editor is not None:
        argument_error('-e/--editor', "argument 'file' is required")
    elif args.highlight is not None:
        argument_error('-l/--highlight', "argument 'file' is required")

if args.py_recursion is not None:
    try:
        sys.setrecursionlimit(args.py_recursion)
    except BaseException as e:
        argument_error('-r/--py-recursion', e)

if args.indent is not None:
    if args.indent < 1:
        argument_error('-s/--indent/--tabsize', 'value is below 1')
    pys_sys._indent = args.indent

if args.P:
    for cwd in {'', '.', getcwd()}:
        remove_python_path(cwd)

code = 0
flags = DEFAULT

for condition, flag in [
    (args.notebook           or USE_NOTEBOOK,                                NOTEBOOK),
    (args.classic_line_shell or is_environ(ENV_PYSCRIPT_CLASSIC_LINE_SHELL), CLASSIC_LINE_SHELL),
    (args.no_color           or not COLORIZE,                                NO_COLOR),
    (args.no_color_prompt    or is_environ(ENV_PYSCRIPT_NO_COLOR_PROMPT),    NO_COLOR_PROMPT),
    (args.debug,                                                             DEBUG),
    (args.no_warning,                                                        NO_WARNING),
    (args.q,                                                                 DONT_SHOW_BANNER_ON_SHELL)
]:
    if condition:
        flags |= flag

colored = not (flags & NO_COLOR)
pys_sys.argv = argv = ['', *arg]

if PYGMENTS and colored and args.highlight_style is not None:
    try:
        pys_sys._pygments_shell_style = get_style_by_name(args.highlight_style)
    except BaseException as e:
        argument_error('-ls/--highlight-style', e)

def clean_up() -> None:
    g = globals()

    for name in {
        'ArgumentParser', 'CLASSIC_LINE_SHELL', 'DEBUG', 'DEFAULT', 'i', 'index', 'is_environ', 'fd', 'HLFMT_HTML',
        'kernel32', 'ENV_PYSCRIPT_CLASSIC_LINE_SHELL', 'ENV_PYSCRIPT_NO_COLOR_PROMPT', 'BUILTIN_FORMATER_HIGHLIGHT_MAP',
        'args', 'HLFMT_ANSI', 'HLFMT_BBCODE', 'HLFMT_LATEX', 'OPTIONAL', 'PYGMENTS', 'NOTEBOOK', 'NO_COLOR', 'flag',
        'NO_WARNING', 'NO_COLOR_PROMPT', 'PygmentsPyScriptLexer', 'PysFileBuffer', 'REMAINDER', 'colored', 'parser',
        'USE_NOTEBOOK', '__version__', '_namespace_to_symbol_table', 'arg_index', 'argc', 'argument_error', 'file',
        'arguments_requiring_value', 'argv', 'base', 'clean_up', 'condition', 'ctypes', 'execute', 'load_editor_module',
        'find_module_path', 'getcwd', 'highlight', 'load_file', 'module_path', 'arg', 'pys_highlight', 'pys_sys',
        'remove_python_path', 'EDITORS', 'editor', 'compile_regex', 'normpath', 'can_colorize', 'COLORIZE',
        'arguments_requiring_argv', 'parser_color', 'get_style_by_name', 'get_formatter_by_name', 'is_object_of',
        'PygmentsPyScriptStyle'
    }:
        g.pop(name, None)

def load_editor_module(name: str) -> tuple[type | None, bool]:
    if name not in EDITORS:
        return None, False

    module = getattr(editor, name, None)
    if module is None:
        return None, False

    class_name = compile_regex(r'Pys[A-Za-z0-9_]+Editor').fullmatch
    support_name = compile_regex(r'[A-Z0-9_]+_SUPPORT').fullmatch

    cls = None
    support = None
    for name in dir(module):
        if not (cls is None or support is None):
            return cls, support
        elif class_name(name) and cls is None:
            cls = getattr(module, name)
        elif support_name(name) and support is None:
            support = getattr(module, name)

    return None, False

def load_file(path) -> PysFileBuffer:
    normalized = normpath(path)

    def open_error(message: str) -> None:
        argument_error('file', f"can't open file \"{normalized}\": {message}")

    try:
        with open(normalized, 'r', encoding=pys_sys.encoding) as file:
            return PysFileBuffer(file, normalized)
    except FileNotFoundError:
        if args.editor is None:
            open_error("No such file or directory")
    except PermissionError:
        open_error("Permission denied")
    except IsADirectoryError:
        open_error("Path is not a file")
    except NotADirectoryError:
        open_error("Attempting to access directory from file")
    except (OSError, IOError):
        open_error("Attempting to access a system directory or file")
    except UnicodeDecodeError:
        open_error("Bad file")
    except BaseException as e:
        argument_error('file', f"file \"{normalized}\": Unexpected error: {e}")

    return PysFileBuffer('', normalized)

def execute(file: PysFileBuffer) -> None:
    global code

    inspect = args.inspect
    symtab = _namespace_to_symbol_table(undefined, file)

    clean_up()

    result = pys_runner(
        file=file,
        mode='exec',
        symbol_table=symtab,
        flags=flags
    )

    code, _ = result.end_process()

    if inspect:
        if sys.stderr.closed:
            code = 1
        elif sys.stdout.closed or sys.stdin.closed:
            io_closed = join([f'sys.{std}' for std in ('stdout', 'stdin') if getattr(sys, std).closed])
            pys_print(f"Cannot run interactive shell: {io_closed} closed", file=sys.stderr)
            code = 1
        else:
            code = pys_shell(
                globals=result.context.symbol_table,
                flags=result.context.flags | DONT_SHOW_BANNER_ON_SHELL,
                parser_flags=result.parser_flags
            )

if args.file is not None:
    argv[0] = args.file
    file = load_file(args.file)

    if args.editor is not None:
        cls, supported = load_editor_module(args.editor)
        if not supported:
            argument_error('-e/--editor', f"'{args.editor}' mode not supported")
        try:
            cls(
                file,
                indent=pys_sys._indent,
                colored=colored,
                style=getattr(pys_sys, '_pygments_shell_style', None)
            ).run()
        except BaseException as e:
            argument_error('-e/--editor', e)

    elif args.highlight is not None:
        try:
            if args.highlight.startswith('!'):
                if not PYGMENTS:
                    raise NotImplementedError('pygments module not found')
                pys_print(highlight(
                    code=file.text,
                    lexer=PygmentsPyScriptLexer(stripnl=False, stripall=False, ensurenl=False),
                    formatter=get_formatter_by_name(
                        args.highlight.removeprefix('!'),
                        style=getattr(pys_sys, '_pygments_shell_style', PygmentsPyScriptStyle),
                        full=args.highlight_full
                    )
                ))
            else:
                if args.highlight not in BUILTIN_FORMATER_HIGHLIGHT_MAP:
                    raise KeyError('unknown formatter')
                pys_print(pys_highlight(
                    source=file,
                    formatter=BUILTIN_FORMATER_HIGHLIGHT_MAP[args.highlight]
                ))
        except BaseException as e:
            argument_error('-l/--highlight', e)

    else:
        execute(file)

elif args.module is not None:
    _, module_path = find_module_path(None, args.module, '__main__')
    if module_path is None:
        argument_error('-m/--module', f"can't find module \"{args.module}\"")

    file = load_file(module_path)
    argv[0] = file.name
    execute(file)

elif args.command is not None:
    argv[0] = '-c'
    execute(PysFileBuffer(args.command, '<arg-command>'))

else:
    clean_up()
    code = pys_shell(globals=undefined, flags=flags)

sys.exit(code)