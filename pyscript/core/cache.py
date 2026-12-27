from .bases import Pys
from .constants import PYSCRIPT_PATH, CORE_PATH, LIBRARIES_PATH, SITE_PACKAGES_PATH, CONFIGURATIONS_PATH
from .utils.debug import print_display, print_traceback
from .utils.decorators import immutable, uninheritable, singleton
from .utils.generic import clear_shell
from .utils.module import get_module_candidate
from .utils.path import base

from types import ModuleType
from typing import Any, Literal

import sys
import os

pys_sys = ModuleType(
    'sys',
    "This is a sys module for PyScript, which provides necessary attributes, functions, and objects for the PyScript "
    "environment. It is designed to be used within the PyScript runtime and should not be confused with the standard "
    "Python sys module."
)

def intern_object(object: Any) -> Any:
    try:
        return pys_sys.interns.setdefault(
            # slice object in python<3.12 is unhashable. This part doesn't store tuples that contain slices
            (slice, (object.start, object.stop, object.step))
            if sys.version_info < (3, 12) and isinstance(object, slice) else
            (type(object), object),
            object
        )
    except TypeError:
        return object

pys_sys.__running_shell__ = False
pys_sys.__running_breakpoint__ = False
pys_sys.builtin_module_names = tuple(
    os.path.splitext(module)[0]
    for module in os.listdir(LIBRARIES_PATH)
    if get_module_candidate(os.path.join(LIBRARIES_PATH, module)) is not None
)
pys_sys.path = [LIBRARIES_PATH]
pys_sys.loading_modules = set()
pys_sys.modules = {}
pys_sys.interns = {}
pys_sys.singletons = {}
pys_sys.argv = ['']
pys_sys.encoding = 'utf-8'
pys_sys.intern_object = intern_object
pys_sys.displayhook = print_display
pys_sys.excepthook = print_traceback
pys_sys.clearhook = clear_shell
pys_sys.pyscript_path = PYSCRIPT_PATH
pys_sys.core_path = CORE_PATH
pys_sys.libraries_path = LIBRARIES_PATH
pys_sys.site_packages_path = SITE_PACKAGES_PATH
pys_sys.configurations_path = CONFIGURATIONS_PATH
pys_sys.platlibdir = base(LIBRARIES_PATH)
pys_sys.executable = f'{base(sys.executable)} -m pyscript'
pys_sys.ps1 = '>>> '
pys_sys.ps2 = '... '
pys_sys._is_gil_enabled = lambda : pys_sys.gil
pys_sys._indent = 4

if SITE_PACKAGES_PATH is not None:
    pys_sys.path.append(SITE_PACKAGES_PATH)

for name in (
    '_clear_internal_caches', '_is_immortal', '_is_interned', 'byteorder', 'exit', 'float_info', 'float_repr_style',
    'get_int_max_str_digits', 'getallocatedblocks', 'getdefaultencoding', 'getfilesystemencodeerrors', 'flags',
    'getfilesystemencoding', 'getrecursionlimit', 'getrefcount', 'getsizeof', 'getswitchinterval', 'gettotalrefcount',
    'getunicodeinternedsize', 'hash_info', 'hexversion', 'int_info', 'intern', 'is_finalizing', 'maxsize', 'maxunicode',
    'platform', 'set_int_max_str_digits', 'setrecursionlimit', 'setswitchinterval', 'stderr', 'stdin', 'stdout',
    'thread_info'
):
    if hasattr(sys, name):
        setattr(pys_sys, name, getattr(sys, name))

@immutable
@uninheritable
@singleton
class PysUndefined(Pys):

    __slots__ = ()

    def __repr__(self) -> Literal['undefined']:
        return 'undefined'

    def __bool__(self) -> Literal[False]:
        return False

# sentinel
undefined = PysUndefined()