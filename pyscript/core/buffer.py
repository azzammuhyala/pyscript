from .bases import Pys
from .utils.decorators import immutable
from .utils.generic import setimuattr
from .utils.path import normpath
from .utils.string import normstr

from io import IOBase
from types import BuiltinMethodType
from typing import Iterable, Optional

@immutable
class PysBuffer(Pys):
    __slots__ = ()

class PysFileBuffer(PysBuffer):

    __slots__ = ('text', 'name')

    def __new__(
        cls,
        text: 'str | bytes | bytearray | Iterable | BuiltinMethodType | IOBase | PysFileBuffer',
        name: Optional[str | bytes] = None
    ) -> 'PysFileBuffer':

        if isinstance(text, PysFileBuffer):
            return text
        elif isinstance(text, IOBase):
            name = normpath(getattr(text, 'name', '<io>') if name is None else name, absolute=False)
            text = normstr(text)
        else:
            name = '<string>' if name is None else normpath(name, absolute=False)
            text = normstr(text)

        self = super().__new__(cls)
        setimuattr(self, 'text', text)
        setimuattr(self, 'name', name)
        return self

    def __repr__(self) -> str:
        return f'<FileBuffer from {self.name!r}>'