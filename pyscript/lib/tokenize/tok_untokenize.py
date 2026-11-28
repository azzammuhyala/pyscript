from pyscript.core.checks import is_keyword, is_left_bracket, is_right_bracket
from pyscript.core.mapping import SYMBOLS_TOKEN_MAP
from pyscript.core.token import TOKENS, PysToken
from pyscript.core.utils.decorators import immutable, uninheritable, singleton
from pyscript.core.utils.generic import get_sequence

from typing import Iterable

@immutable
@uninheritable
@singleton
class TokenValueError:

    def __repr__(self):
        return '\\ERROR'

token_value_error = TokenValueError()

def untokenize(iterable: Iterable[PysToken], *, indent: int = 4) -> str:
    iterable = tuple(iterable)
    indent_character =  ' ' * indent

    parts = []
    add_space = False
    newline = True
    brackets_stack = 0

    T_NULL = TOKENS['NULL']
    T_NONE = TOKENS['NONE']
    T_KEYWORD = TOKENS['KEYWORD']
    T_IDENTIFIER = TOKENS['IDENTIFIER']
    T_LITERAL = frozenset([TOKENS['NUMBER'], TOKENS['STRING']])
    T_NEWLINE = TOKENS['NEWLINE']
    T_COMMENT = TOKENS['COMMENT']

    for i, token in enumerate(iterable):
        type = token.type
        value = token.value

        if isinstance(value, tuple) and len(value) == 2 and callable(func := value[1]):
            try:
                value = func()
            except:
                value = token_value_error

        if type == T_NULL:
            break

        elif type == T_NEWLINE:
            stack = (
                brackets_stack - 1
                if brackets_stack > 0 and is_right_bracket(get_sequence(iterable, i + 1, token).type) else
                brackets_stack
            )
            parts.append(f'\n{indent_character * stack}')
            newline = True
            add_space = False
            continue

        elif type == T_KEYWORD:
            parts.append(f'{" " if add_space else ""}{value}')
            add_space = True

        elif type == T_IDENTIFIER:
            parts.append(f'${value}' if is_keyword(value) else f'{" " if add_space else ""}{value}')
            add_space = True

        elif type in T_LITERAL:
            parts.append(f'{" " if add_space else ""}{value!r}')
            add_space = True

        elif type == T_COMMENT:
            parts.append(f'{"" if newline else " "}#{value}')
            add_space = False

        elif type == T_NONE:
            parts.append(token.position.file.text[token.position.start:token.position.end])
            add_space = True

        elif is_left_bracket(type):
            brackets_stack += 1
            parts.append(SYMBOLS_TOKEN_MAP[type])
            add_space = False

        elif is_right_bracket(type):
            if brackets_stack > 0:
                brackets_stack -= 1
            parts.append(SYMBOLS_TOKEN_MAP[type])
            add_space = False

        else:
            parts.append(SYMBOLS_TOKEN_MAP[type])
            add_space = False

        newline = False

    return ''.join(parts)