from ..typedefs import ExcType, ExcValue

from importlib import import_module
from inspect import currentframe
from subprocess import run
from types import FrameType, ModuleType, UnionType
from typing import TYPE_CHECKING, Any, Sequence

import os
import sys

if TYPE_CHECKING:
    from ..exceptions import PysTraceback

getattribute = object.__getattribute__
setimuattr = object.__setattr__
delimuattr = object.__delattr__
dinit = dict.__init__
drepr = dict.__repr__
dor = dict.__or__
dror = dict.__ror__
dior = dict.__ior__
dcontains = dict.__contains__
dgetitem = dict.__getitem__
dsetitem = dict.__setitem__
ddelitem = dict.__delitem__
dget = dict.get
dpop = dict.pop
dkeys = dict.keys
ditems = dict.items

if sys.version_info >= (3, 15):
    dfrozen = frozendict
else:
    from types import MappingProxyType as dfrozen

def boundary(value: Any, min_value: Any, max_value: Any) -> Any:
    return max(min_value, min(max_value, value))

def can_colorize() -> bool:
    if is_environ('NO_COLOR'):
        return False
    elif is_environ('FORCE_COLOR'):
        return True
    elif get_environ('TERM') == 'dumb':
        return False

    elif not hasattr(sys.stdout, 'fileno'):
        return False

    elif sys.platform == 'win32':
        try:
            import nt
            if not nt._supports_virtual_terminal():
                return False
        except:
            pass

    try:
        return os.isatty(sys.stdout.fileno())
    except:
        pass

    return hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()

USE_NOTEBOOK = False

try:
    from IPython import get_ipython  # type: ignore
    if type(get_ipython()).__name__ in (
        'ZMQInteractiveShell',     # Jupyter Notebook / Lab
        'Shell',                   # Google Colab
        'TerminalInteractiveShell' # IPython Terminal
    ):
        from IPython.display import clear_output  # type: ignore
        def clear_shell() -> None:
            clear_output()
        USE_NOTEBOOK = True
except:
    pass

if USE_NOTEBOOK:
    pass
elif sys.platform == 'win32':
    def clear_shell() -> None:
        run('cls', shell=True)
else:
    def clear_shell() -> None:
        run('clear', shell=True)

def try_import(name: str) -> ModuleType | None:
    try:
        return import_module(name)
    except:
        pass

def traceback_args(traceback: 'PysTraceback | None') -> tuple[ExcType, ExcValue, 'PysTraceback'] | \
                                                        tuple[None, None, None]:
    return (None, None, None) if traceback is None else (
        (exception, None, traceback)
        if isinstance(exception := traceback.exception, type) else
        (type(exception), exception, traceback)
    )

def get_frame(deep: int = 0) -> FrameType | None:
    deep += 1
    frame = currentframe()
    while deep > 0 and frame:
        frame = frame.f_back
        deep -= 1
    return frame

def get_locals(deep: int = 0) -> dict[str, Any]:
    frame = get_frame(deep + 1)
    if frame:
        locals = frame.f_locals
        return locals if isinstance(locals, dict) else dict(locals)
    return {}

def get_sequence(object: Sequence, key: Any, default: Any = None) -> Any:
    try:
        return object[key]
    except LookupError:
        return default

def get_environ(key: str, default: str | None = None) -> str | None:
    if sys.flags.ignore_environment:
        return default
    try:
        return os.environ.get(key, default)
    except:
        return default

def is_environ(key: str) -> bool:
    return get_environ(key) is not None

def is_object_of(obj: object | type, class_or_tuple: type | UnionType | tuple[type | UnionType, ...]) -> bool:

    """
    Returns whether an object is derived from a parent class.
    The object here can be an initialized object, which calls `isinstance(obj, class_or_type)`,
    or a class type, which calls `issubclass(obj, class_or_tuple)`.
    """

    return (
        isinstance(obj, class_or_tuple) or
        (isinstance(obj, type) and issubclass(obj, class_or_tuple))
    )