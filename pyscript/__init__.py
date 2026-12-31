"""
PyScript is a programming language written in Python. \
This language is not isolated and is directly integrated with the Python's library and namespace levels.
"""

if __import__('sys').version_info < (3, 10):
    raise ImportError("Python version 3.10 and above is required to run PyScript")

from . import core

from .core.constants import (
    DEFAULT, NO_COLOR, NO_WARNING, SILENT, DEBUG, RETURN_RESULT, DONT_SHOW_BANNER_ON_SHELL, CLASSIC_LINE_SHELL,
    NO_COLOR_PROMPT, NOTEBOOK, LEXER_HIGHLIGHT, DICT_TO_JSDICT, INTERACTIVE_MODE
)
from .core.cache import pys_sys, undefined
from .core.highlight import (
    HLFMT_HTML, HLFMT_ANSI, HLFMT_BBCODE, HLFMT_LATEX, pys_highlight, PygmentsPyScriptStyle, PygmentsPyScriptLexer,
    PygmentsPyScriptShellLexer
)
from .core.runner import pys_runner, pys_exec, pys_eval, pys_require, pys_shell
from .core.version import version, version_info, __version__, __date__, __author__

__all__ = (
    'core',
    'DEFAULT',
    'NO_COLOR',
    'NO_WARNING',
    'SILENT',
    'DEBUG',
    'RETURN_RESULT',
    'DONT_SHOW_BANNER_ON_SHELL',
    'CLASSIC_LINE_SHELL',
    'NO_COLOR_PROMPT',
    'NOTEBOOK',
    'LEXER_HIGHLIGHT',
    'DICT_TO_JSDICT',
    'INTERACTIVE_MODE',
    'HLFMT_HTML',
    'HLFMT_ANSI',
    'HLFMT_BBCODE',
    'HLFMT_LATEX',
    'undefined',
    'pys_sys',
    'version',
    'version_info',
    'pys_highlight',
    'pys_runner',
    'pys_exec',
    'pys_eval',
    'pys_require',
    'pys_shell',
    'PygmentsPyScriptStyle',
    'PygmentsPyScriptLexer',
    'PygmentsPyScriptShellLexer'
)