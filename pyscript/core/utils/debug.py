from ..constants import ENV_PYSCRIPT_NO_EXCEPTHOOK
from ..exceptions import PysTraceback, PysSignal
from ..typedefs import ExcType, ExcValue
from .generic import is_environ

from sys import excepthook
from io import IOBase
from types import TracebackType
from typing import Any

import sys

def pys_print(*values: Any, sep: str = ' ', end: str = '\n', file: IOBase = sys.stdout, flush: bool = False) -> None:
    file.write(sep.join(map(str, values)) + end)
    if flush:
        file.flush()

def print_display(value: Any) -> None:
    if value is not None:
        pys_print(repr(value))

def print_traceback(exc_type: ExcType, exc_value: ExcValue, exc_tb: PysTraceback) -> None:
    pys_print(exc_tb.string_traceback(), file=sys.stderr)

def pys_excepthook(exc_type: ExcType, exc_value: ExcValue, exc_tb: TracebackType) -> None:
    if exc_type is PysSignal and (traceback := exc_value.result.error) is not None:
        print_traceback(None, None, traceback)
        pys_print('\nThe above PyScript exception was the direct cause of the following exception:\n', file=sys.stderr)
    excepthook(exc_type, exc_value, exc_tb)

def single_excepthook(args) -> None:
    pys_excepthook(args.exc_type, args.exc_value, args.exc_traceback)

if not is_environ(ENV_PYSCRIPT_NO_EXCEPTHOOK):
    try:
        import threading
        threading.excepthook = single_excepthook
    except:
        pass

    sys.excepthook = pys_excepthook
    sys.unraisablehook = single_excepthook