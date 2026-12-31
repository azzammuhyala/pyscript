from .buffer import PysFileBuffer
from .cache import pys_sys
from .checks import is_blacklist_python_builtin, is_private_attribute
from .constants import OTHER_PATH, NO_COLOR, CLASSIC_LINE_SHELL, NO_COLOR_PROMPT
from .context import PysContext
from .exceptions import PysSignal
from .handlers import handle_call
from .position import PysPosition
from .pystypes import PysFunction, PysPythonFunction, PysBuiltinFunction, PysPrinter, PysHelper
from .results import PysRunTimeResult
from .shell import PysClassicLineShell, PysPromptToolkitLineShell, ADVANCE_LINE_SHELL_SUPPORT
from .symtab import new_module_namespace
from .typedefs import CanNormToStr, ForBuffer
from .utils.ansi import acolor
from .utils.debug import pys_print
from .utils.generic import dkeys, get_sequence, is_object_of as isobjectof, dfrozen
from .utils.module import find_module_path, set_python_path, remove_python_path
from .utils.path import base, normpath
from .utils.string import normstr

from cmath import inf, infj, nan, nanj, isclose
from importlib import import_module
from inspect import signature
from types import (
    BuiltinFunctionType, BuiltinMethodType, FunctionType, MethodType, ModuleType, NoneType, NotImplementedType,
    WrapperDescriptorType, MethodWrapperType, MethodDescriptorType, ClassMethodDescriptorType, MappingProxyType
)
from typing import Any, Callable, Iterable, Mapping

import builtins
import os
import sys

real_number = (int, float)
real_complex_number = real_number + (complex,)
sequence = (list, tuple, set)
optional_mapping = (dict, NoneType)
static_wrapper_function = (staticmethod,)
wrapper_function = (MethodType, PysPythonFunction, classmethod)
python_function = (
    FunctionType, BuiltinFunctionType, BuiltinMethodType, MethodDescriptorType, WrapperDescriptorType,
    MethodWrapperType, ClassMethodDescriptorType
)

pyvars = builtins.vars
pydir = builtins.dir

def _magic_method(
    context: PysContext,
    position: PysPosition,
    object: Any,
    name: str,
    *args, **kwargs
) -> Any | NotImplementedType:
    method = getattr(object, name, None)
    if callable(method):
        handle_call(method, context, position)
        return method(*args, **kwargs)
    return NotImplemented

def _unpack_comprehension_function(context: PysContext, position: PysPosition, function: Callable) -> Callable:
    check = final = function
    length = offset = 0

    b_isinstance = isinstance

    if b_isinstance(function, wrapper_function):
        check = function.__func__
        offset += 2 if b_isinstance(function, PysPythonFunction) else 1
    elif b_isinstance(function, static_wrapper_function):
        check = function.__func__
    elif b_isinstance(function, type):
        offset += 1
        check = function.__new__
        if check is object.__new__:
            check = function.__init__

    if b_isinstance(check, PysFunction):
        length = max(check.__code__.parameters_length - offset, 0)
    elif b_isinstance(check, python_function):
        parameters = signature(check).parameters
        length = max(len(parameters) - offset, 0)
        if length == 1 and any(p.kind == p.VAR_POSITIONAL for p in parameters.values()):
            length = 2

    if length == 0:
        def final(item):
            return function()
    elif length > 1:
        def final(item):
            return function(*item)

    handle_call(function, context, position)
    return final

try:
    with (
        open(normpath(OTHER_PATH, 'copyright'), encoding=pys_sys.encoding) as copyright,
        open(normpath(OTHER_PATH, 'credits'), encoding=pys_sys.encoding) as credits,
        open(normpath(OTHER_PATH, 'license'), encoding=pys_sys.encoding) as license
    ):
        pys_sys.copyright = copyright.read()
        copyright = PysPrinter('copyright', pys_sys.copyright)
        credits = PysPrinter('credits', credits.read())
        license = PysPrinter('license', license.read())
except:
    pys_sys.copyright = ''
    copyright = PysPrinter('copyright')
    credits = PysPrinter('credits')
    license = PysPrinter('license')

help = PysHelper()

@PysBuiltinFunction
def require(context: PysContext, position: PysPosition, name: CanNormToStr) -> ModuleType | Any:

    """
    require(name: str | bytes) -> ModuleType | Any

    Import a PyScript module.

    name: A name or path of the module to be imported.
    """

    name, *components = normstr(name).split('>')
    filename = context.file.name
    path, module_path = find_module_path(filename, name)

    if module_path is None:
        if name == '_pyscript':
            from .. import core as module
        elif name == 'builtins':
            module = pys_builtins
        elif name == 'sys':
            module = pys_sys
        else:
            path = module_path = name

    if module_path is not None:
        modules = pys_sys.modules
        module = modules.get(module_path, None)

        if module is None:
            loading_modules = pys_sys.loading_modules

            if os.path.isdir(module_path):
                raise ModuleNotFoundError(f"No module named {name!r}: Invalid module")

            elif module_path in loading_modules:
                raise ImportError(
                    f"cannot import module name {name!r} from partially initialized module {filename!r}, "
                    "mostly during circular import"
                )

            try:
                loading_modules.add(module_path)

                try:
                    with open(module_path, 'r', encoding=pys_sys.encoding) as file:
                        file = PysFileBuffer(file, module_path)
                except FileNotFoundError as e:
                    raise ModuleNotFoundError(f"No module named {name!r}") from e
                except (IsADirectoryError, NotADirectoryError) as e:
                    raise ModuleNotFoundError(f"No module named {name!r}: Invalid module") from e
                except BaseException as e:
                    raise ImportError(f"Cannot import module named {name!r}: {e}") from e

                # circular import problem solved
                from .runner import pys_runner

                symbol_table, module = new_module_namespace(file=module_path, name=base(path))

                # minimize circular imports (python standard)
                modules[module_path] = module

                result = pys_runner(
                    file=file,
                    mode='exec',
                    symbol_table=symbol_table,
                    context_parent=context,
                    context_parent_entry_position=position
                )

                if result.error:
                    raise PysSignal(PysRunTimeResult().failure(result.error))

                # this can also get circular imports
                # modules[module_path] = module

            except:
                modules.pop(module_path, None)
                raise

            finally:
                loading_modules.discard(module_path)

    for component in components:
        module = getattr(module, component)

    return module

@PysBuiltinFunction
def pyimport(context: PysContext, position: PysPosition, name: CanNormToStr) -> ModuleType:

    """
    pyimport(name: str | bytes) -> ModuleType

    Import a Python module.

    name: A name of the module to be imported.
    """

    dirpath = os.path.dirname(context.file.name)
    try:
        set_python_path(dirpath)
        return import_module(normstr(name))
    finally:
        remove_python_path(dirpath)

@PysBuiltinFunction
def breakpoint(context: PysContext, position: PysPosition) -> None:

    """
    Pauses program execution and enters shell debugging mode.
    """

    if getattr(pys_sys, '__running_breakpoint__', False):
        raise RuntimeError("another breakpoint is still running")

    # circular import problem solved
    from .runner import pys_runner

    flags = context.flags
    symbol_table = context.symbol_table
    colored = not (flags & NO_COLOR)
    colored_prompt = not (flags & NO_COLOR_PROMPT)
    scopes = []
    shell = (
        PysClassicLineShell
        if not ADVANCE_LINE_SHELL_SUPPORT or flags & CLASSIC_LINE_SHELL else
        PysPromptToolkitLineShell
    )(
        '(Pdb) ', '...   ',
        indent=pys_sys._indent,
        colored=colored,
        style=getattr(pys_sys, '_pygments_shell_style', None)
    )

    if colored and colored_prompt:
        shell.ps1 = f'{acolor("magenta", style="bold")}(Pdb) {acolor("reset")}'
        shell.ps2 = f'{acolor("magenta", style="bold")}...   {acolor("reset")}'

    def show_line():
        pys_print(f'> {context.file.name}({position.start_line}){context.name}')

    show_line()

    try:
        pys_sys.__running_breakpoint__ = True

        while True:

            try:
                text = shell.prompt()
                if text == 1:
                    pys_print("*** Unable to clean up namespace", file=sys.stderr)
                    continue

                split = ('exit',) if text == 0 else text.split()
                command, *args = split if split else ('', ())

                if command in ('c', 'continue'):
                    return

                elif command in ('h', 'help'):
                    pys_print(
                        "\n"
                        "Documented commands:\n"
                        "====================\n"
                        "(c)ontinue          : Exit the debugger and continue the program.\n"
                        "(d)own [count]      : Decrease the scope level (default one) to the older frame.\n"
                        "(h)elp              : Show this help display.\n"
                        "(l)ine              : Show the position where breakpoint() was called.\n"
                        "(q)uit / exit [code]: Exit the interpreter by throwing SystemExit.\n"
                        "(u)p [count]        : Increase the scope level (default one) to the older frame.\n"
                    )

                elif command in ('l', 'line'):
                    show_line()

                elif command in ('q', 'quit', 'exit'):
                    code = get_sequence(args, 0, '0')
                    raise SystemExit(int(code) if code.isdigit() else code)

                elif command in ('u', 'up'):
                    count = get_sequence(args, 0, '')
                    for _ in range(int(count) if count.isdigit() else 1):
                        if scopes:
                            symbol_table = scopes.pop()
                        else:
                            pys_print('*** Oldest frame')
                            break

                elif command in ('d', 'down'):
                    count = get_sequence(args, 0, '')
                    parent = symbol_table.parent
                    for _ in range(int(count) if count.isdigit() else 1):
                        if parent is None:
                            pys_print('*** Newest frame')
                            break
                        else:
                            scopes.append(symbol_table)
                            symbol_table = parent

                else:
                    exit_code, exit = pys_runner(
                        file=PysFileBuffer(text, '<breakpoint>'),
                        mode='single',
                        symbol_table=symbol_table
                    ).end_process()

                    if exit:
                        raise SystemExit(exit_code)

            except KeyboardInterrupt:
                pys_print('\r--KeyboardInterrupt--', file=sys.stderr)

            except EOFError as e:
                raise SystemExit from e

    finally:
        pys_sys.__running_breakpoint__ = False

@PysBuiltinFunction
def globals(context: PysContext, position: PysPosition) -> dict[str, Any]:

    """
    Returns a dictionary containing the current global scope of variables.

    NOTE: Modifying the contents of a dictionary within a program or module scope will affect that scope. However,
    this does not apply to local scopes (creating a new dictionary).
    """

    original = context.symbol_table
    symbol_table = original.parent

    if symbol_table:
        result = {}

        while symbol_table:
            result = symbol_table.symbols | result
            symbol_table = symbol_table.parent

        return result

    return original.symbols

@PysBuiltinFunction
def locals(context: PysContext, position: PysPosition) -> dict[str, Any]:

    """
    Returns a dictionary containing the current local scope of variables.

    NOTE: Changing the contents of the dictionary will affect the scope.
    """

    return context.symbol_table.symbols

@PysBuiltinFunction
def vars(context: PysContext, position: PysPosition, *args) -> dict[str, Any] | MappingProxyType[str, Any]:

    """
    Without arguments, equivalent to locals(). With an argument, equivalent to object.__dict__.
    """

    return pyvars(*args) if args else context.symbol_table.symbols

@PysBuiltinFunction
def dir(context: PysContext, position: PysPosition, *args) -> list[str]:

    """
    If called without an argument, return the names in the current scope. Else, return an alphabetized list of names
    comprising (some of) the attributes of the given object, and of attributes reachable from it. If the object supplies
    a method named __dir__, it will be used; otherwise the default dir() logic is used and returns:
        for a module object: the module's attributes.
        for a class object: its attributes, and recursively the attributes of its bases.
        for any other object: its attributes, its class's attributes, and recursively the attributes of its class's base
            classes.
    """

    return pydir(*args) if args else sorted(dkeys(context.symbol_table.symbols))

@PysBuiltinFunction
def exec(context: PysContext, position: PysPosition, source: ForBuffer, globals: dict | None = None) -> None:

    """
    exec(source: str | bytes | bytearray | Iterable | IOBase | BuiltinMethodType, globals: dict | None = None) -> None

    Executes PyScript code statements from the given source.

    source: A string containing the code statements to be executed.
    globals: The namespace scope for the code that can be accessed, modified, and deleted. If not provided, the current
             local scope will be used.
    """

    if not isinstance(globals, optional_mapping):
        raise TypeError("exec(): globals must be dict")

    # circular import problem solved
    from .runner import pys_runner

    result = pys_runner(
        file=PysFileBuffer(source, '<exec>'),
        mode='exec',
        symbol_table=context.symbol_table if globals is None else new_module_namespace(symbols=globals)[0],
        context_parent=context,
        context_parent_entry_position=position
    )

    if result.error:
        raise PysSignal(PysRunTimeResult().failure(result.error))

@PysBuiltinFunction
def eval(context: PysContext, position: PysPosition, source: ForBuffer, globals: dict | None = None) -> Any:

    """
    eval(source: str | bytes | bytearray | Iterable | IOBase | BuiltinMethodType, globals: dict | None = None) -> Any

    Executes a PyScript code expression from the given source.

    source: A string containing the code statements to be executed.
    globals: The namespace scope for the code that can be accessed, modified, and deleted. If not provided, the current
             local scope will be used.
    """

    if not isinstance(globals, optional_mapping):
        raise TypeError("eval(): globals must be dict")

    # circular import problem solved
    from .runner import pys_runner

    result = pys_runner(
        file=PysFileBuffer(source, '<eval>'),
        mode='eval',
        symbol_table=context.symbol_table if globals is None else new_module_namespace(symbols=globals)[0],
        context_parent=context,
        context_parent_entry_position=position
    )

    if result.error:
        raise PysSignal(PysRunTimeResult().failure(result.error))

    return result.value

@PysBuiltinFunction
def ce(context: PysContext, position: PysPosition, a: Any , b: Any , *, rel_tol: Any = 1e-9, abs_tol: Any = 0) -> Any:

    """
    ce(a: Any, b: Any, *, rel_tol: Any = 1e-9, abs_tol: Any = 0) -> Any
    a ~= b

    Comparing two objects a and b to close equal.

    a, b: Two objects to be compared. If both are integer, float, or complex, it calls the `cmath.isclose()` function.
          Otherwise, it will attempt to call the __ce__ method (if both fail, it calls the negated __nce__ method) of
          one of the two objects. If all else fails, it will throw a TypeError.
    rel_tol: maximum difference for being considered "close", relative to the magnitude of the input values.
    abs_tol: maximum difference for being considered "close", regardless of the magnitude of the input values.
    """

    b_isinstance = isinstance
    if b_isinstance(a, real_complex_number) and b_isinstance(b, real_complex_number):
        return isclose(a, b, rel_tol=rel_tol, abs_tol=abs_tol)

    result = _magic_method(context, position, a, '__ce__', b, rel_tol=rel_tol, abs_tol=abs_tol)
    if result is NotImplemented:
        result = _magic_method(context, position, b, '__ce__', a, rel_tol=rel_tol, abs_tol=abs_tol)
        if result is NotImplemented:
            result = _magic_method(context, position, a, '__nce__', b, rel_tol=rel_tol, abs_tol=abs_tol)
            if result is NotImplemented:
                result = _magic_method(context, position, b, '__nce__', a, rel_tol=rel_tol, abs_tol=abs_tol)
                if result is NotImplemented:
                    raise TypeError(
                        f"unsupported operand type(s) for ~= or ce(): {type(a).__name__!r} and {type(b).__name__!r}"
                    )
            result = not result

    return result

@PysBuiltinFunction
def nce(context: PysContext, position: PysPosition, a: Any, b: Any, *, rel_tol: Any = 1e-9, abs_tol: Any = 0) -> Any:

    """
    nce(a: Any, b: Any, *, rel_tol: Any = 1e-9, abs_tol: Any = 0) -> Any
    a ~! b

    Comparing two objects a and b to not close equal.

    a, b: Two objects to be compared. If both are integer, float, or complex, it calls the `not cmath.isclose()`
          function. Otherwise, it attempts to call the __nce__ method (if both fail, it calls the negated __ce__ method)
          of one of the two objects. If both fail, it throws a TypeError.
    rel_tol: maximum difference for being considered "close", relative to the magnitude of the input values.
    abs_tol: maximum difference for being considered "close", regardless of the magnitude of the input values.
    """

    b_isinstance = isinstance
    if b_isinstance(a, real_complex_number) and b_isinstance(b, real_complex_number):
        return not isclose(a, b, rel_tol=rel_tol, abs_tol=abs_tol)

    result = _magic_method(context, position, a, '__nce__', b, rel_tol=rel_tol, abs_tol=abs_tol)
    if result is NotImplemented:
        result = _magic_method(context, position, b, '__nce__', a, rel_tol=rel_tol, abs_tol=abs_tol)
        if result is NotImplemented:
            result = _magic_method(context, position, a, '__ce__', b, rel_tol=rel_tol, abs_tol=abs_tol)
            if result is NotImplemented:
                result = _magic_method(context, position, b, '__ce__', a, rel_tol=rel_tol, abs_tol=abs_tol)
                if result is NotImplemented:
                    raise TypeError(
                        f"unsupported operand type(s) for ~! or nce(): {type(a).__name__!r} and {type(b).__name__!r}"
                    )
            result = not result

    return result

@PysBuiltinFunction
def increment(context: PysContext, position: PysPosition, object: Any) -> Any:

    """
    increment(object: Any) -> Any
    object++
    ++object

    Increase to the object. If the given type is integer or float, it will increment by 1, if the given type is unpack
    assignment (list, tuple, or set), it will increment each element. Otherwise, it will attempt to call the
    __increment__ method, which if unsuccessful will throw a TypeError.
    """

    b_isinstance = isinstance
    if b_isinstance(object, real_number):
        return object + 1
    elif b_isinstance(object, sequence):
        return tuple(_pyincrement(context, position, obj) for obj in object)

    result = _magic_method(context, position, object, '__increment__')
    if result is NotImplemented:
        raise TypeError(f"bad operand type for unary ++ or increment(): {type(object).__name__!r}")

    return result

@PysBuiltinFunction
def decrement(context: PysContext, position: PysPosition, object: Any) -> Any:

    """
    decrement(object: Any) -> Any
    object--
    --object

    Decrease to the object. If the given type is integer or float, it will decrement by 1, if the given type is unpack
    assignment (list, tuple, or set), it will decrement each element. Otherwise, it will attempt to
    call the __decrement__ method, which if unsuccessful will throw a TypeError.
    """

    b_isinstance = isinstance
    if b_isinstance(object, real_number):
        return object - 1
    elif b_isinstance(object, sequence):
        return tuple(_pydecrement(context, position, obj) for obj in object)

    result = _magic_method(context, position, object, '__decrement__')
    if result is NotImplemented:
        raise TypeError(f"bad operand type for unary -- or decrement(): {type(object).__name__!r}")

    return result

@PysBuiltinFunction
def unpack(
    context: PysContext,
    position: PysPosition,
    function: Callable,
    args: Iterable = (),
    kwargs: Mapping = dfrozen({})
) -> Any:

    """
    unpack(function: Callable, args: Iterable = (), kwargs: Mapping = dfrozen({})) -> Any

    A replacement function for Python's argument unpack on function calls, which uses the syntax
    `function(*args, **kwargs)`.

    function: the function to be called.
    args: regular arguments (iterable object).
    kwargs: keyword arguments (mapping object).
    """

    handle_call(function, context, position)
    return function(*args, **kwargs)

@PysBuiltinFunction
def comprehension(
    context: PysContext,
    position: PysPosition,
    iterable: Iterable[Any],
    wrap: Callable,
    condition: Callable | None = None
) -> map:

    """
    comprehension(
        iterable: Iterable[Any],
        wrap: Callable,
        condition: Callable | None = None
    ) -> map

    A replacement function for Python's list comprehension, which uses the syntax
    `[wrap for item in iterable if condition]`.

    iterable: The iterable object to be iterated.
    wrap: The function that wraps the results of the iteration (Unpack per-iteration if parameter is more than 1).
    condition: The function that filters the iteration (Unpack per-iteration if parameter is more than 1).
    """

    if not callable(wrap):
        raise TypeError("comprehension(): wrap must be callable")
    if not (condition is None or callable(condition)):
        raise TypeError("comprehension(): condition must be callable")

    return map(
        _unpack_comprehension_function(context, position, wrap),
        iterable if condition is None else
        filter(_unpack_comprehension_function(context, position, condition), iterable)
    )

_pyincrement = increment.__func__
_pydecrement = decrement.__func__

builtin_attributes = {
    name: getattr(builtins, name)
    for name in pydir(builtins)
    if not (is_private_attribute(name) or is_blacklist_python_builtin(name))
} | {
    'true': True,
    'false': False,
    'nil': None,
    'none': None,
    'null': None,
    'inf': inf,
    'infj': infj,
    'nan': nan,
    'nanj': nanj,
    'copyright': copyright,
    'credits': credits,
    'license': license,
    'help': help,
    'require': require,
    'pyimport': pyimport,
    'breakpoint': breakpoint,
    'globals': globals,
    'locals': locals,
    'vars': vars,
    'dir': dir,
    'exec': exec,
    'eval': eval,
    'ce': ce,
    'nce': nce,
    'increment': increment,
    'decrement': decrement,
    'unpack': unpack,
    'comprehension': comprehension,
    'isobjectof': isobjectof
}

pys_builtins = ModuleType(
    'builtins',
    "Built-in functions, types, exceptions, and other objects.\n\n"
    "This module provides direct access to all 'built-in' identifiers of PyScript and Python."
)

pys_builtins.__dict__.update(builtin_attributes)
pys_builtins.__all__ = tuple(builtin_attributes)
del builtin_attributes