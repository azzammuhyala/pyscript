from .bases import Pys
from .constants import NO_COLOR
from .utils.ansi import acolor
from .utils.string import indent

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    # circular import problem solved
    from .context import PysContext
    from .position import PysPosition
    from .results import PysRunTimeResult

class PysTraceback(Pys):

    __slots__ = ('exception', 'context', 'position', 'primary', 'implicit')

    def __init__(
        self,
        exception: BaseException | type[BaseException],
        context: 'PysContext',
        position: 'PysPosition',
        primary: 'PysTraceback | None' = None,
        implicit: bool = False
    ) -> None:

        self.exception = exception
        self.context = context
        self.position = position
        self.primary = primary
        self.implicit = implicit

    def __repr__(self) -> str:
        return f'<traceback of {self.exception!r}>'

    def string_traceback(self) -> str:
        context = self.context
        position = self.position
        colored = not (context.flags & NO_COLOR)

        if colored:
            reset = acolor('reset')
            bred = acolor('red', style='bold')
            magenta = acolor('magenta')
            bmagenta = acolor('magenta', style='bold')
        else:
            reset = ''
            bred = ''
            magenta = ''
            bmagenta = ''

        frames = []

        while context:
            is_positionless = position.is_positionless
            context_name = context.name

            frames.append(
                f'  File {magenta}"{position.file.name}"{reset}' +
                ('' if is_positionless else f', line {magenta}{position.start_line}{reset}') +
                ('' if context_name is None else f', in {magenta}{context_name}{reset}') +
                ('' if is_positionless else f'\n{indent(position.format_error_arrow(colored), 4)}')
            )

            position = context.parent_entry_position
            context = context.parent

        found_duplicated_frame = 0
        strings_traceback = ''
        last_frame = ''

        for frame in reversed(frames):
            if frame == last_frame:
                found_duplicated_frame += 1
            else:
                if found_duplicated_frame > 0:
                    strings_traceback += f'  [Previous line repeated {found_duplicated_frame} more times]\n'
                    found_duplicated_frame = 0
                strings_traceback += frame + '\n'
                last_frame = frame

        if found_duplicated_frame > 0:
            strings_traceback += f'  [Previous line repeated {found_duplicated_frame} more times]\n'

        result = f'Traceback (most recent call last):\n{strings_traceback}'

        try:
            if isinstance(self.exception, type):
                exception_message = f'{bmagenta}{self.exception.__name__}{reset}'
            else:
                exception_message = f'{bmagenta}{type(self.exception).__name__}{reset}'
                message = str(self.exception)
                if message:
                    exception_message += f': {magenta}{message}{reset}'
        except:
            result += f'{bred}<unprintable exception>{reset}'
        else:
            result += exception_message

        if self.primary:
            return f'{self.primary.string_traceback()}\n\n' + (
                "The above exception was the direct cause of the following exception"
                if self.implicit else
                "During handling of the above exception, another exception occurred"
            ) + f':\n\n{result}'

        return result

class PysSignal(Pys, BaseException):

    __slots__ = ('result',)

    def __init__(self, result: 'PysRunTimeResult') -> None:
        super().__init__()
        self.result = result

    def __str__(self) -> str:
        return '<signal>' if (error := self.result.error) is None else (
            exception.__name__
            if isinstance(exception := error.exception, type) else
            type(exception).__name__ + (f': {message}' if (message := str(exception)) else '')
        )