from typing import Any, Iterable, TypeAlias, Union, TYPE_CHECKING
from types import BuiltinMethodType
from io import IOBase

if TYPE_CHECKING:
    # NOTE: for beartype / typechecker find the class type
    import pyscript

# WARNING: rename all these with F2 doesn't work for all refrences

CanNormToStr: TypeAlias = str | bytes | bytearray | Iterable | IOBase | BuiltinMethodType
ForBuffer: TypeAlias = Union[CanNormToStr, 'pyscript.core.buffer.PysFileBuffer']
Namespace: TypeAlias = 'dict[str, Any] | pyscript.core.symtab.PysSymbolTable | pyscript.core.cache.PysUndefined | None'
ExcType: TypeAlias = type[BaseException]
ExcValue: TypeAlias = BaseException | None
ExitCode: TypeAlias = int | Any