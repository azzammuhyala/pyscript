# from .pysbuiltins import ce, nce
from .token import TOKENS
from .utils.ansi import BOLD, acolor
from .utils.generic import dfrozen

from operator import (
    not_, is_, is_not, eq, ne, lt, gt, le, ge, add, sub, mul, truediv, floordiv, pow, matmul, mod, and_, or_, xor,
    lshift, rshift, iadd, isub, imul, itruediv, ifloordiv, ipow, imatmul, imod, iand, ior, ixor, ilshift, irshift, pos,
    neg, inv
)

contains       = lambda a, b : a in b
not_contains   = lambda a, b : a not in b
and_op         = lambda a, b : a and b
or_op          = lambda a, b : a or b
nullish_op     = lambda a, b : b if a is None else a
not_isinstance = lambda a, b : not isinstance(a, b)
typeof         = lambda a : type(a).__name__

GET_BINARY_FUNCTION = {
    TOKENS['IS']: is_,
    TOKENS['IS_NOT']: is_not,
    TOKENS['INSTANCEOF']: isinstance,
    TOKENS['NOT_INSTANCEOF']: not_isinstance,
    TOKENS['PERCENT']: mod,
    TOKENS['AMPERSAND']: and_,
    TOKENS['STAR']: mul,
    TOKENS['PLUS']: add,
    TOKENS['MINUS']: sub,
    TOKENS['SLASH']: truediv,
    TOKENS['LESS_THAN']: lt,
    TOKENS['GREATER_THAN']: gt,
    TOKENS['AT']: matmul,
    TOKENS['CIRCUMFLEX']: xor,
    TOKENS['PIPE']: or_,
    TOKENS['DOUBLE_AMPERSAND']: and_op,
    TOKENS['DOUBLE_STAR']: pow,
    TOKENS['DOUBLE_SLASH']: floordiv,
    TOKENS['DOUBLE_LESS_THAN']: lshift,
    TOKENS['DOUBLE_EQUAL']: eq,
    TOKENS['DOUBLE_GREATER_THAN']: rshift,
    TOKENS['DOUBLE_QUESTION']: nullish_op,
    TOKENS['DOUBLE_PIPE']: or_op,
    TOKENS['EQUAL_EXCLAMATION']: ne,
    TOKENS['EQUAL_PERCENT']: imod,
    TOKENS['EQUAL_AMPERSAND']: iand,
    TOKENS['EQUAL_STAR']: imul,
    TOKENS['EQUAL_PLUS']: iadd,
    TOKENS['EQUAL_MINUS']: isub,
    TOKENS['EQUAL_SLASH']: itruediv,
    TOKENS['EQUAL_LESS_THAN']: le,
    TOKENS['EQUAL_GREATER_THAN']: ge,
    TOKENS['EQUAL_AT']: imatmul,
    TOKENS['EQUAL_CIRCUMFLEX']: ixor,
    TOKENS['EQUAL_PIPE']: ior,
    # TOKENS['EQUAL_TILDE']: ce,
    TOKENS['EQUAL_DOUBLE_STAR']: ipow,
    TOKENS['EQUAL_DOUBLE_SLASH']: ifloordiv,
    TOKENS['EQUAL_DOUBLE_LESS_THAN']: ilshift,
    TOKENS['EQUAL_DOUBLE_GREATER_THAN']: irshift,
    TOKENS['EQUAL_DOUBLE_QUESTION']: nullish_op,
    TOKENS['EXCLAMATION_GREATER_THAN']: not_contains,
    TOKENS['MINUS_GREATER_THAN']: contains,
    TOKENS['LESS_THAN_GREATER_THAN']: ne,
    # TOKENS['EXCLAMATION_TILDE']: nce
}.__getitem__

GET_UNARY_FUNCTION = {
    TOKENS['TYPEOF']: typeof,
    TOKENS['EXCLAMATION']: not_,
    TOKENS['PLUS']: pos,
    TOKENS['MINUS']: neg,
    TOKENS['TILDE']: inv
}.__getitem__

GET_VALUE_FROM_CONSTANT_KEYWORDS = {
    'True': True,
    'False': False,
    'None': None,
    'true': True,
    'false': False,
    'nil': None,
    'none': None,
    'null': None
}.__getitem__

GET_ACOLOR = {
    'reset': acolor('reset'),
    'magenta': acolor('magenta'),
    'bold-magenta': acolor('magenta', style=BOLD),
    'bold-red': acolor('red', style=BOLD)
}.__getitem__

HIGHLIGHT_MAP = dfrozen({
    'default': '#D4D4D4',
    'keyword': '#C586C0',
    'keyword-constant': '#307CD6',
    'keyword-other': '#1F52B3',
    'identifier': '#8CDCFE',
    'identifier-constant': '#2EA3FF',
    'identifier-function': '#DCDCAA',
    'identifier-type': '#4EC9B0',
    'number': '#B5CEA8',
    'string': '#CE9178',
    'escape': '#D7BA71',
    'brackets-0': '#FFD705',
    'brackets-1': '#D45DBA',
    'brackets-2': '#1A9FFF',
    'comment': '#549952',
    'invalid': '#B51819'
})

TAG_VERSION_MAP = dfrozen({
    'a': 'alpha',
    'b': 'beta',
    'rc': 'release candidate',
    'dev': 'development',
    'post': 'post'
})

ESCAPE_CHARACTERS_MAP = dfrozen({
    '\\': '\\',
    "'": "'",
    '"': '"',
    'n': '\n',
    'r': '\r',
    't': '\t',
    'b': '\b',
    'f': '\f',
    'a': '\a',
    'v': '\v'
})

ESCAPE_LATEX_MAP = dfrozen({
    '&': r'\&',
    '%': r'\%',
    '$': r'\$',
    '#': r'\#',
    '_': r'\_',
    '{': r'\{',
    '}': r'\}',
    '~': r'\textasciitilde{}',
    '^': r'\textasciicircum{}',
    '\\': r'\textbackslash{}',
    '\t': r'~~~~',
    ' ': r'~'
})

BASE_INTEGER_LITERAL = dfrozen({
    'b': (2, '01'),
    'o': (8, '01234567'),
    'x': (16, '0123456789abcdefABCDEF')
})

ESCAPE_LITERAL_LENGTH = dfrozen({
    'x': 2,
    'u': 4,
    'U': 8
})

BRACKETS_MAP = dfrozen({
    TOKENS['LEFT_PARENTHESIS']: TOKENS['RIGHT_PARENTHESIS'],
    TOKENS['LEFT_SQUARE']: TOKENS['RIGHT_SQUARE'],
    TOKENS['LEFT_CURLY']: TOKENS['RIGHT_CURLY']
})

SYMBOLS_TOKEN_MAP = dfrozen({
    TOKENS['NULL']: '\0',
    TOKENS['IS']: 'is',
    TOKENS['IS_NOT']: 'is not',
    TOKENS['TYPEOF']: 'typeof',
    TOKENS['INSTANCEOF']: 'instanceof',
    TOKENS['NOT_INSTANCEOF']: 'not instanceof',
    TOKENS['NEWLINE']: '\n',
    TOKENS['EXCLAMATION']: '!',
    TOKENS['COMMENT']: '#',
    TOKENS['PERCENT']: '%',
    TOKENS['AMPERSAND']: '&',
    TOKENS['RIGHT_PARENTHESIS']: ')',
    TOKENS['LEFT_PARENTHESIS']: '(',
    TOKENS['STAR']: '*',
    TOKENS['PLUS']: '+',
    TOKENS['COMMA']: ',',
    TOKENS['MINUS']: '-',
    TOKENS['DOT']: '.',
    TOKENS['SLASH']: '/',
    TOKENS['COLON']: ':',
    TOKENS['SEMICOLON']: ';',
    TOKENS['LESS_THAN']: '<',
    TOKENS['EQUAL']: '=',
    TOKENS['GREATER_THAN']: '>',
    TOKENS['QUESTION']: '?',
    TOKENS['AT']: '@',
    TOKENS['LEFT_SQUARE']: '[',
    TOKENS['RIGHT_SQUARE']: ']',
    TOKENS['CIRCUMFLEX']: '^',
    TOKENS['LEFT_CURLY']: '{',
    TOKENS['PIPE']: '|',
    TOKENS['RIGHT_CURLY']: '}',
    TOKENS['TILDE']: '~',
    TOKENS['DOUBLE_AMPERSAND']: '&&',
    TOKENS['DOUBLE_STAR']: '**',
    TOKENS['DOUBLE_PLUS']: '++',
    TOKENS['DOUBLE_MINUS']: '--',
    TOKENS['DOUBLE_SLASH']: '//',
    TOKENS['DOUBLE_LESS_THAN']: '<<',
    TOKENS['DOUBLE_EQUAL']: '==',
    TOKENS['DOUBLE_GREATER_THAN']: '>>',
    TOKENS['DOUBLE_QUESTION']: '??',
    TOKENS['DOUBLE_PIPE']: '||',
    TOKENS['TRIPLE_DOT']: '...',
    TOKENS['EQUAL_EXCLAMATION']: '!=',
    TOKENS['EQUAL_PERCENT']: '%=',
    TOKENS['EQUAL_AMPERSAND']: '&=',
    TOKENS['EQUAL_STAR']: '*=',
    TOKENS['EQUAL_PLUS']: '+=',
    TOKENS['EQUAL_MINUS']: '-=',
    TOKENS['EQUAL_SLASH']: '/=',
    TOKENS['EQUAL_COLON']: ':=',
    TOKENS['EQUAL_LESS_THAN']: '<=',
    TOKENS['EQUAL_GREATER_THAN']: '>=',
    TOKENS['EQUAL_AT']: '@=',
    TOKENS['EQUAL_CIRCUMFLEX']: '^=',
    TOKENS['EQUAL_PIPE']: '|=',
    TOKENS['EQUAL_TILDE']: '~=',
    TOKENS['EQUAL_DOUBLE_STAR']: '**=',
    TOKENS['EQUAL_DOUBLE_SLASH']: '//=',
    TOKENS['EQUAL_DOUBLE_LESS_THAN']: '<<=',
    TOKENS['EQUAL_DOUBLE_GREATER_THAN']: '>>=',
    TOKENS['EQUAL_DOUBLE_QUESTION']: '??=',
    TOKENS['EXCLAMATION_GREATER_THAN']: '!>',
    TOKENS['MINUS_GREATER_THAN']: '->',
    TOKENS['LESS_THAN_GREATER_THAN']: '<>',
    TOKENS['EQUAL_ARROW']: '=>',
    TOKENS['EXCLAMATION_TILDE']: '~!'
})