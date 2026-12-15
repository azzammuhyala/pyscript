from typing import TYPE_CHECKING, Any, Callable, Iterable, Literal

if TYPE_CHECKING:
    from .core.buffer import PysFileBuffer
    from .core.cache import PysUndefined
    from .core.context import PysContext
    from .core.highlight import PysHighlightFormatter
    from .core.position import PysPosition
    from .core.results import PysExecuteResult
    from .core.symtab import PysSymbolTable
    from .core.version import PysVersionInfo

    from io import IOBase
    from types import BuiltinMethodType, ModuleType

from . import core as core
from .core.highlight import (
    PygmentsPyScriptStyle as PygmentsPyScriptStyle,
    PygmentsPyScriptLexer as PygmentsPyScriptLexer,
    PygmentsPyScriptShellLexer as PygmentsPyScriptShellLexer
)

DEFAULT: int
NO_COLOR: int
NO_WARNING: int
SILENT: int
DEBUG: int
RETURN_RESULT: int
DONT_SHOW_BANNER_ON_SHELL: int
CLASSIC_LINE_SHELL: int
NO_COLOR_PROMPT: int
NOTEBOOK: int
LEXER_HIGHLIGHT: int
DICT_TO_JSDICT: int

HLFMT_HTML: PysHighlightFormatter
HLFMT_ANSI: PysHighlightFormatter
HLFMT_BBCODE: PysHighlightFormatter
HLFMT_LATEX: PysHighlightFormatter

pys_sys: ModuleType
undefined: PysUndefined
version: str
version_info: PysVersionInfo

def pys_highlight(
    source: str | bytes | bytearray | Iterable | BuiltinMethodType | IOBase | PysFileBuffer,
    formatter: Callable[[str, PysPosition, str], str] | None = None,
    max_bracket_level: int = 3
) -> str: ...

def pys_runner(
    file: PysFileBuffer,
    mode: Literal['exec', 'eval', 'single'],
    symbol_table: PysSymbolTable,
    flags: int | None = None,
    parser_flags: int = DEFAULT,
    context_parent: PysContext | None = None,
    context_parent_entry_position: PysPosition | None = None
) -> PysExecuteResult: ...

def pys_exec(
    source: str | bytes | bytearray | Iterable | BuiltinMethodType | IOBase | PysFileBuffer,
    globals: dict[str, Any] | PysSymbolTable | PysUndefined | None = None,
    flags: int = DEFAULT,
    parser_flags: int = DEFAULT
) -> None | PysExecuteResult: ...

def pys_eval(
    source: str | bytes | bytearray | Iterable | BuiltinMethodType | IOBase | PysFileBuffer,
    globals: dict[str, Any] | PysSymbolTable | PysUndefined | None = None,
    flags: int = DEFAULT,
    parser_flags: int = DEFAULT
) -> Any | PysExecuteResult: ...

def pys_require(
    name: str | bytes,
    flags: int = DEFAULT
) -> ModuleType | Any: ...

def pys_shell(
    globals: dict[str, Any] | PysSymbolTable | PysUndefined | None = None,
    flags: int = DEFAULT,
    parser_flags: int = DEFAULT
) -> int | Any: ...

__version__: str
__date__: str
__author__: tuple[str, ...]
__all__: tuple[str, ...]