from .bases import Pys
from .typedefs import ForBuffer
from .utils.decorators import immutable
from .utils.generic import setimuattr
from .utils.path import normpath
from .utils.string import normstr

from io import IOBase

@immutable
class PysBuffer(Pys):
    __slots__ = ()

class PysFileBuffer(PysBuffer):

    __slots__ = ('text', 'name')

    def __new__(cls, text: ForBuffer, name: str | None = None) -> 'PysFileBuffer':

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