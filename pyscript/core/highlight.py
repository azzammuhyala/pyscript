from .bases import Pys
from .buffer import PysFileBuffer
from .checks import is_constant_keyword, is_left_bracket, is_bracket, is_public_attribute
from .constants import KEYWORDS, CONSTANT_KEYWORDS, LEXER_HIGHLIGHT
from .lexer import PysLexer
from .mapping import HIGHLIGHT_MAP, ESCAPE_LATEX_MAP, BRACKETS_MAP
from .position import PysPosition
from .pysbuiltins import pys_builtins
from .token import TOKENS
from .utils.ansi import acolor
from .utils.decorators import typecheck
from .utils.generic import dfrozen
from .utils.string import normstr

from html import escape as html_escape
from re import compile as compile_regex, escape as regex_escape
from typing import Callable, Iterator

BUILTIN_TYPES = frozenset(
    name
    for name, object in pys_builtins.__dict__.items()
    if is_public_attribute(name) and isinstance(object, type)
)

BUILTIN_FUNCTIONS = frozenset(
    name 
    for name, object in pys_builtins.__dict__.items()
    if is_public_attribute(name) and callable(object) and not isinstance(object, type)
)

def _sortlendescent(iterable):
    return sorted(iterable, key=lambda item: -len(item))

try:
    from pygments.lexer import RegexLexer, include, bygroups
    from pygments.style import Style
    from pygments.token import (
        _TokenType, Comment, Error, Escape, Generic, Keyword, Name, Number, Operator, Punctuation, String, Whitespace
    )
    from pygments.unistring import xid_start, xid_continue

    _brackets_tokens = dfrozen({index: getattr(Punctuation, f'Brackets{index}') for index in range(3)})
    _set_constant_keywords = frozenset(CONSTANT_KEYWORDS)
    _keywords = '|'.join(_sortlendescent(KEYWORDS))
    _unicode_name = f'[{xid_start}][{xid_continue}]*'
    _newlines = r'\r\n|\r|\n'
    _integer = r'[0-9](?:_?[0-9])*'
    _scientific = f'(?:[eE][+-]?{_integer})'
    _imaginary = r'[jJiI]?'
    _dollar = r'(?:\$(?:[^\S\r\n]*))?'
    _follow_identifier = rf'(\s+)(?!(?:{_keywords})\b)({_dollar}{_unicode_name})\b'
    _raw_string_prefixes = r'((?:R|r|BR|RB|Br|rB|Rb|bR|br|rb))'
    _string_or_bytes_prefixes = r'((?:B|b)?)'

    class PygmentsPyScriptStyle(Pys, Style):

        """
        Pygments style for PyScript language.
        """

        name = 'pyscript'
        aliases = ['pyscript', 'pyslang', 'pyscript-programming-language']

        styles = {
            Keyword: HIGHLIGHT_MAP['keyword'],
            Keyword.Constant: HIGHLIGHT_MAP['keyword-constant'],
            Keyword.Codetag: HIGHLIGHT_MAP['keyword-other'],
            Name: HIGHLIGHT_MAP['identifier'],
            Name.Variable: HIGHLIGHT_MAP['identifier'],
            Name.Constant: HIGHLIGHT_MAP['identifier-constant'],
            Name.Function: HIGHLIGHT_MAP['identifier-function'],
            Name.Class: HIGHLIGHT_MAP['identifier-type'],
            Name.Function.Builtin: HIGHLIGHT_MAP['identifier-function'],
            Name.Class.Builtin: HIGHLIGHT_MAP['identifier-type'],
            Number: HIGHLIGHT_MAP['number'],
            Number.Affix: HIGHLIGHT_MAP['keyword-other'],
            Number.Bin: HIGHLIGHT_MAP['number'],
            Number.Binary: HIGHLIGHT_MAP['number'],
            Number.Oct: HIGHLIGHT_MAP['number'],
            Number.Octal: HIGHLIGHT_MAP['number'],
            Number.Hex: HIGHLIGHT_MAP['number'],
            Number.Hexa: HIGHLIGHT_MAP['number'],
            Number.HexaDecimal: HIGHLIGHT_MAP['number'],
            Number.Float: HIGHLIGHT_MAP['number'],
            Number.Integer: HIGHLIGHT_MAP['number'],
            String: HIGHLIGHT_MAP['string'],
            String.Affix: HIGHLIGHT_MAP['keyword-other'],
            String.Delimiter: HIGHLIGHT_MAP['string'],
            String.Escape: HIGHLIGHT_MAP['escape'],
            String.Escape.Octal: HIGHLIGHT_MAP['escape'],
            String.Escape.Oct: HIGHLIGHT_MAP['escape'],
            String.Escape.Hex: HIGHLIGHT_MAP['escape'],
            String.Escape.Hexa: HIGHLIGHT_MAP['escape'],
            String.Escape.HexaDecimal: HIGHLIGHT_MAP['escape'],
            String.Escape.Uni: HIGHLIGHT_MAP['escape'],
            String.Escape.Unicode: HIGHLIGHT_MAP['escape'],
            String.Escape.UniName: HIGHLIGHT_MAP['escape'],
            String.Escape.UnicodeName: HIGHLIGHT_MAP['escape'],
            String.Escape.Invalid: HIGHLIGHT_MAP['invalid'],
            String.Escape.Error: HIGHLIGHT_MAP['invalid'],
            Escape: HIGHLIGHT_MAP['escape'],
            Escape.Octal: HIGHLIGHT_MAP['escape'],
            Escape.Oct: HIGHLIGHT_MAP['escape'],
            Escape.Hex: HIGHLIGHT_MAP['escape'],
            Escape.Hexa: HIGHLIGHT_MAP['escape'],
            Escape.HexaDecimal: HIGHLIGHT_MAP['escape'],
            Escape.Uni: HIGHLIGHT_MAP['escape'],
            Escape.Unicode: HIGHLIGHT_MAP['escape'],
            Escape.UniName: HIGHLIGHT_MAP['escape'],
            Escape.UnicodeName: HIGHLIGHT_MAP['escape'],
            Escape.Invalid: HIGHLIGHT_MAP['invalid'],
            Escape.Error: HIGHLIGHT_MAP['invalid'],
            Operator: HIGHLIGHT_MAP['default'],
            Punctuation: HIGHLIGHT_MAP['default'],
            Whitespace: HIGHLIGHT_MAP['default'],
            Comment: HIGHLIGHT_MAP['comment'],
            Comment.Single: HIGHLIGHT_MAP['comment'],
            Error: HIGHLIGHT_MAP['invalid'],
            Generic.Prompt: HIGHLIGHT_MAP['keyword-other'],
            Punctuation.Brackets0: HIGHLIGHT_MAP['brackets-0'],
            Punctuation.Brackets1: HIGHLIGHT_MAP['brackets-1'],
            Punctuation.Brackets2: HIGHLIGHT_MAP['brackets-2']
        }

    class PygmentsPyScriptLexer(Pys, RegexLexer):

        """
        Pygments lexer for PyScript language.
        """

        name = 'pyscript'
        url = 'https://azzammuhyala.github.io/pyscript'
        aliases = ['pyscript', 'pyslang', 'pyscript-programming-language']
        filenames = ['*.pys']

        tokens = {

            'root': [
                # Strings
                (
                    _raw_string_prefixes + r"(''')", 
                    bygroups(String.Affix, String.Delimiter), 
                    'raw-string-apostrophe-triple'
                ),
                (
                    _raw_string_prefixes + r'(""")', 
                    bygroups(String.Affix, String.Delimiter), 
                    'raw-string-quotation-triple'
                ),
                (
                    _string_or_bytes_prefixes + r"(''')", 
                    bygroups(String.Affix, String.Delimiter), 
                    'string-apostrophe-triple'
                ),
                (
                    _string_or_bytes_prefixes + r'(""")', 
                    bygroups(String.Affix, String.Delimiter), 
                    'string-quotation-triple'
                ),
                (
                    _raw_string_prefixes + r"(')", 
                    bygroups(String.Affix, String.Delimiter), 
                    'raw-string-apostrophe-single'
                ),
                (
                    _raw_string_prefixes + r'(")', 
                    bygroups(String.Affix, String.Delimiter), 
                    'raw-string-quotation-single'
                ),
                (
                    _string_or_bytes_prefixes + r"(')", 
                    bygroups(String.Affix, String.Delimiter), 
                    'string-apostrophe-single'
                ),
                (
                    _string_or_bytes_prefixes + r'(")', 
                    bygroups(String.Affix, String.Delimiter), 
                    'string-quotation-single'
                ),

                # Numbers
                (
                    rf'\b(0[bB])([01](?:_?[01])*)({_imaginary})\b',
                    bygroups(Number.Affix, Number.Bin, Number.Affix)
                ),
                (
                    rf'\b(0[oO])([0-7](?:_?[0-7])*)({_imaginary})\b',
                    bygroups(Number.Affix, Number.Oct, Number.Affix)
                ),
                (
                    rf'\b(0[xX])([0-9a-fA-F](?:_?[0-9a-fA-F])*)({_imaginary})\b',
                    bygroups(Number.Affix, Number.Hex, Number.Affix)
                ),
                (
                    rf'(?<!\w)((?:(?:{_integer})?\.{_integer}|{_integer}\.){_scientific}?)({_imaginary})(?!\w)',
                    bygroups(Number.Float, Number.Affix)
                ),
                (
                    rf'\b({_integer}{_scientific})({_imaginary})\b',
                    bygroups(Number.Float, Number.Affix)
                ),
                (
                    rf'\b({_integer})({_imaginary})\b',
                    bygroups(Number.Integer, Number.Affix)
                ),

                # Comments
                (r'#', Comment.Single, 'in-comment'),

                # Class definition
                (rf'\b(class)\b{_follow_identifier}', bygroups(Keyword.Constant, Whitespace, Name.Class)),

                # Function definition
                (rf'\b(function|func)\b{_follow_identifier}', bygroups(Keyword.Constant, Whitespace, Name.Function)),

                # Keywords
                (rf'\b({"|".join(_sortlendescent(frozenset(KEYWORDS) ^ _set_constant_keywords))})\b', Keyword),
                (rf'\b({"|".join(_sortlendescent(_set_constant_keywords))})\b', Keyword.Constant),

                # Built-in types and exceptions
                (rf'{_dollar}\b(?:{"|".join(_sortlendescent(BUILTIN_TYPES))})\b', Name.Class.Builtin),

                # Built-in functions
                (rf'{_dollar}\b(?:{"|".join(_sortlendescent(BUILTIN_FUNCTIONS))})\b', Name.Function.Builtin),

                # Function calls
                (rf'{_dollar}\b{_unicode_name}\b(?=\s*\()', Name.Function),

                # Constants
                (rf'{_dollar}\b(?:[A-Z_]*[A-Z][A-Z0-9_]*)\b', Name.Constant),

                # Variables
                (rf'{_dollar}\b{_unicode_name}\b', Name.Variable),

                # Punctuation and operators
                (rf'[\(\),;\[\]{{}}]|\\(?:{_newlines})', Punctuation),
                (r'\.\.\.', Keyword.Constant),
                (
                    r'\*\*=|//=|<<=|>>=|\?\?=|&&|\*\*|\+\+|--|//|<<|==|>>|\?\?|\|\||!=|%=|&=|\*=|\+=|-=|/=|:=|<=|>=|@=|'
                    r'^=|\|=|~=|->|=>|!>|~!|<>|[!%&\*\+\-\./:<=>\?@^\|~]', Operator
                ),

                # Whitespaces
                (r'\s+', Whitespace),

                # Invalid tokens
                (r'\\.', Error),
                (r'\$(?:[^\S\r\n]*).?', Error)
            ],

            'code-tags': [
                (r'\b(FIXME|HACK|NOTE|TODO|BUG|XXX)\b', Keyword.Codetag)
            ],

            'string-escapes': [
                (rf'\\([nrtbfav\'"\\]|{_newlines})', String.Escape),
                (r'\\[0-7]{1,3}', String.Escape.Oct),
                (r'\\x[0-9A-Fa-f]{2}', String.Escape.Hex),
                (r'\\u[0-9A-Fa-f]{4}', String.Escape.Uni),
                (r'\\U[0-9A-Fa-f]{8}', String.Escape.Uni),
                (r'\\N\{[^}]+\}', String.Escape.UniName),
                (r'\\.', String.Escape.Error)
            ],

            'raw-string-escapes': [
                (rf'\\([\'"\\]|{_newlines})', String)
            ],

            'raw-string-apostrophe-triple': [
                (r"'''", String.Delimiter, '#pop'),
                include('raw-string-escapes'),
                (rf'{_newlines}|.', String)
            ],

            'raw-string-quotation-triple': [
                (r'"""', String.Delimiter, '#pop'),
                include('raw-string-escapes'),
                (rf'{_newlines}|.', String)
            ],

            'string-apostrophe-triple': [
                (r"'''", String.Delimiter, '#pop'),
                include('string-escapes'),
                include('code-tags'),
                (rf'{_newlines}|.', String)
            ],

            'string-quotation-triple': [
                (r'"""', String.Delimiter, '#pop'),
                include('string-escapes'),
                include('code-tags'),
                (rf'{_newlines}|.', String)
            ],

            'raw-string-apostrophe-single': [
                (r"'", String.Delimiter, '#pop'),
                include('raw-string-escapes'),
                (r'.', String)
            ],

            'raw-string-quotation-single': [
                (r'"', String.Delimiter, '#pop'),
                include('raw-string-escapes'),
                (r'.', String)
            ],

            'string-apostrophe-single': [
                (r"'", String.Delimiter, '#pop'),
                include('string-escapes'),
                include('code-tags'),
                (r'.', String)
            ],

            'string-quotation-single': [
                (r'"', String.Delimiter, '#pop'),
                include('string-escapes'),
                include('code-tags'),
                (r'.', String)
            ],

            'in-comment': [
                (r'$', Comment.Single, '#pop'),
                include('code-tags'),
                (r'.', Comment.Single)
            ]

        }

        def get_tokens_unprocessed(self, *args, **kwargs) -> Iterator[tuple[int, _TokenType, str]]:
            brackets_stack = []

            for index, token, value in super().get_tokens_unprocessed(*args, **kwargs):

                if token is Punctuation and len(value) == 1 and is_bracket(token_type := ord(value)):

                    if is_left_bracket(token_type):
                        token = _brackets_tokens[len(brackets_stack) % 3]
                        brackets_stack.append(token_type)
                    elif not (brackets_stack and BRACKETS_MAP[brackets_stack.pop()] == token_type):
                        token = Error
                    else:
                        token = _brackets_tokens[len(brackets_stack) % 3]

                yield index, token, value

    class PygmentsPyScriptShellLexer(PygmentsPyScriptLexer):

        """
        Pygments lexer for PyScript shell.
        """

        tokens = PygmentsPyScriptLexer.tokens.copy()
        tokens['root'] = [
            # Shell prompts
            (r'\A/(clear|clean|exit)\Z', Generic.Prompt)
        ] + tokens['root']

    del (
        _set_constant_keywords, _keywords, _unicode_name, _newlines, _integer, _scientific, _imaginary, _dollar,
        _follow_identifier, _raw_string_prefixes, _string_or_bytes_prefixes
    )

    PYGMENTS = True

except BaseException as e:
    _error = e

    class PygmentsPyScriptStyle(Pys):
        def __new__(cls, *args, **kwargs):
            raise ImportError(f"cannot import module pygments: {_error}") from _error

    class PygmentsPyScriptLexer(Pys):
        def __new__(cls, *args, **kwargs):
            raise ImportError(f"cannot import module pygments: {_error}") from _error

    class PygmentsPyScriptShellLexer(PygmentsPyScriptLexer):
        pass

    PYGMENTS = False

@typecheck
class PysHighlightFormatter(Pys):

    def __init__(
        self,
        content_block: Callable[[PysPosition, str], str],
        open_block: Callable[[PysPosition, str], str],
        close_block: Callable[[PysPosition, str], str]
    ) -> None:

        self.content_block = content_block
        self.open_block = open_block
        self.close_block = close_block

        self._last_type = 'start'
        self._open = False

    def __call__(self, type: str, position: PysPosition, content: str) -> str:
        if type == 'end':
            if self._open:
                result = self.close_block(position, self._last_type)
                self._open = False
            else:
                result = ''
            type = 'start'

        elif type == self._last_type and self._open:
            result = self.content_block(position, content)

        else:
            result = self.close_block(position, self._last_type) if self._open else ''
            result += self.open_block(position, type) + self.content_block(position, content)
            self._open = True

        self._last_type = type
        return result

_latex_escape = compile_regex('|'.join(map(regex_escape, _sortlendescent(ESCAPE_LATEX_MAP.keys())))).sub

def _to_rgb(type):
    color = HIGHLIGHT_MAP.get(type, HIGHLIGHT_MAP['default'])
    return (int(color[i:i+2], 16) for i in range(1, 6, 2))

def _latex_group(match):
    return ESCAPE_LATEX_MAP[match.group()]

HLFMT_HTML = PysHighlightFormatter(
    lambda position, content: normstr(html_escape(content)).replace('\n', '<br>'),
    lambda position, type: f'<span style="color:{HIGHLIGHT_MAP.get(type, HIGHLIGHT_MAP["default"])}">',
    lambda position, type: '</span>',
)

HLFMT_ANSI = PysHighlightFormatter(
    lambda position, content: normstr(content),
    lambda position, type: acolor(_to_rgb(type)),
    lambda position, type: '\x1b[0m',
)

HLFMT_BBCODE = PysHighlightFormatter(
    lambda position, content: normstr(content),
    lambda position, type: f'[color={HIGHLIGHT_MAP.get(type, HIGHLIGHT_MAP["default"])}]',
    lambda position, type: '[/color]',
)

# \usepackage{xcolor}
HLFMT_LATEX = PysHighlightFormatter(
    lambda position, content: normstr(_latex_escape(_latex_group, content)).replace('\n', r'\\'),
    lambda position, type: '\\textcolor[RGB]{' + ','.join(map(str, _to_rgb(type))) + '}{',
    lambda position, type: '}',
)

del _sortlendescent

@typecheck
def pys_highlight(
    source,
    formatter: Callable[[str, PysPosition, str], str] | None = None,
    max_bracket_level: int = 3
) -> str:

    """
    Highlight a PyScript code from source given.

    Parameters
    ----------
    - source : A PyScript source code (tolerant of syntax errors).

    - formatter : A function to format the code form.

    - max_bracket_level : Maximum difference level of brackets (with circular indexing).

    Returns
    -------
    Highlighted code as a string.
    """

    file = PysFileBuffer(source)

    if max_bracket_level < 0:
        raise ValueError("pys_highlight(): max_bracket_level must be grather than 0")

    if formatter is None:
        formatter = HLFMT_HTML

    lexer = PysLexer(
        file=file,
        parser_flags=LEXER_HIGHLIGHT
    )

    tokens, _ = lexer.make_tokens()
    text = file.text

    result = ''
    last_index = 0
    brackets_stack = []

    T_NULL = TOKENS['NULL']
    T_KEYWORD = TOKENS['KEYWORD']
    T_IDENTIFIER = TOKENS['IDENTIFIER']
    T_NUMBER = TOKENS['NUMBER']
    T_STRING = TOKENS['STRING']
    T_NEWLINE = TOKENS['NEWLINE']
    T_COMMENT = TOKENS['COMMENT']
    T_LEFT_PARENTHESIS = TOKENS['LEFT_PARENTHESIS']
    T_NONE = TOKENS['NONE']
    T_WHITESPACES = frozenset([T_NEWLINE, T_COMMENT])

    for i, token in enumerate(tokens):
        ttype = token.type
        tvalue = token.value
        tposition = token.position

        if ttype == T_NULL:
            type_format = 'end'

        elif ttype == T_KEYWORD:
            type_format = 'keyword-constant' if is_constant_keyword(tvalue) else 'keyword'

        elif ttype == T_IDENTIFIER:
            if tvalue in BUILTIN_TYPES:
                type_format = 'identifier-type'
            elif tvalue in BUILTIN_FUNCTIONS:
                type_format = 'identifier-function'
            else:
                j = i - 1
                while j > 0 and tokens[j].type in T_WHITESPACES:
                    j -= 1
                last_is = tokens[j].match
                if last_is(T_KEYWORD, 'class'):
                    type_format = 'identifier-type'
                elif last_is(T_KEYWORD, 'func', 'function'):
                    type_format = 'identifier-function'
                else:
                    j = i + 1
                    if (j < len(tokens) and tokens[j].type == T_LEFT_PARENTHESIS):
                        type_format = 'identifier-function'
                    else:
                        type_format = 'identifier-constant' if tvalue.isupper() else 'identifier'

        elif ttype == T_NUMBER:
            type_format = 'number'

        elif ttype == T_STRING:
            type_format = 'string'

        elif ttype == T_NEWLINE:
            type_format = 'newline'

        elif ttype == T_COMMENT:
            type_format = 'comment'

        elif is_bracket(ttype):
            if is_left_bracket(ttype):
                type_format = f'brackets-{len(brackets_stack) % max_bracket_level}'
                brackets_stack.append(ttype)
            elif not (brackets_stack and BRACKETS_MAP[brackets_stack.pop()] == ttype):
                type_format = 'invalid'
            else:
                type_format = f'brackets-{len(brackets_stack) % max_bracket_level}'

        elif ttype == T_NONE:
            type_format = 'invalid'

        else:
            type_format = 'default'

        if space := text[last_index:tposition.start]:
            result += formatter('default', PysPosition(file, last_index, tposition.start), space)
        result += formatter(type_format, tposition, text[tposition.start:tposition.end])

        if ttype == T_NULL:
            break

        last_index = tposition.end

    return result