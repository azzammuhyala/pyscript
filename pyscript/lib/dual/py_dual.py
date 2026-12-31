# formula from: https://github.com/BaguetteBunny/dual-lib

from pyscript.core.pysbuiltins import ce, nce
from pyscript.core.utils.decorators import immutable, singleton
from pyscript.core.utils.generic import setimuattr, is_environ

from typing import SupportsIndex

import cmath
import math

np = None
if not is_environ('DUAL_DONT_USE_NUMPY'):
    try:
        import numpy as np
    except:
        pass

@singleton
class _DefaultMath:

    __slots__ = ('_attributes',)

    def __init__(self) -> None:

        def normalize_wrapper(func):
            def normalize(*args, **kwargs):
                result = func(*args, **kwargs)
                return result.real if isinstance(result, complex) and result.imag == 0 else result
            return normalize

        @normalize_wrapper
        def gamma(x):
            if (x.real if isinstance(x, complex) else x) < 0.5:
                return M.pi / (M.sin(M.pi * x) * gamma(1 - x))

            P = (
                0.99999999999980993,
                676.5203681218851,
                -1259.1392167224028,
                771.32342877765313,
                -176.61502916214059,
                12.507343278686905,
                -0.13857109526572012,
                9.9843695780195716e-6,
                1.5056327351493116e-7
            )

            x -= 1
            y = P[0]
            for i in range(1, len(P)):
                y += P[i] / (x + i)

            t = x + 7.5
            return M.sqrt(2 * M.pi) * y * M.exp((x + 0.5) * M.log(t) - t)

        @normalize_wrapper
        def digamma(x):
            is_complex = isinstance(x, complex)
            if (x.real if is_complex else x) < 0.5:
                return digamma(1 - x) - M.pi / M.tan(M.pi * x)

            result = (0j if is_complex else 0)
            while (x.real if is_complex else x) < 16:
                result -= 1 / x
                x += 1

            r = 1 / x
            r_s = r**2
            return result + (
                M.log(x) - 0.5 * r
                - r_s / 12
                + r_s**2 / 120
                - r_s**3 / 252
                + r_s**4 / 240
                - r_s**5 / 132
            )

        @normalize_wrapper
        def sign(x):
            return (x / abs(x) if x != 0 else 0) if isinstance(x, complex) else ((x > 0) - (x < 0))

        self._attributes = {
            key: normalize_wrapper(value) if callable(value) else value
            for key, value in (vars(math) | vars(cmath)).items()
        } | {
            'gamma': gamma,
            'digamma': digamma,
            'sign': sign
        }

    def __getattr__(self, name: str):
        return self._attributes[name]

def _parts(x):
    return (x.real, x.epsilon) if isinstance(x, dual) else (x, 0)

HASH_DUAL = 10**6 + 33
EPSILON_SYMBOL = True
M = _DefaultMath()

@immutable
class dual:

    __slots__ = ('real', 'epsilon')

    def __new__(cls, *args) -> 'dual':
        match len(args):
            case 0:
                real = epsilon = 0
            case 1:
                real, = args
                if isinstance(real, dual):
                    return real
                epsilon = 0
            case _:
                real, epsilon = args
                real, b = _parts(real)
                c, _ = _parts(epsilon)
                epsilon = b + c

        self = super().__new__(cls)
        setimuattr(self, 'real', real)
        setimuattr(self, 'epsilon', epsilon)
        return self

    def __add__(self, other) -> 'dual':
        return dual(
            self.real + other.real,
            self.epsilon + other.epsilon
        ) if isinstance(other, dual) else dual(
            self.real + other,
            self.epsilon
        )

    def __radd__(self, other) -> 'dual':
        return other + self if isinstance(other, dual) else dual(other + self.real, self.epsilon)

    def __sub__(self, other) -> 'dual':
        return dual(
            self.real - other.real,
            self.epsilon - other.epsilon
        ) if isinstance(other, dual) else dual(
            self.real - other,
            self.epsilon
        )

    def __rsub__(self, other) -> 'dual':
        return other - self if isinstance(other, dual) else dual(other - self.real, self.epsilon)

    def __mul__(self, other) -> 'dual':
        return dual(
            self.real * other.real,
            self.real * other.epsilon + self.epsilon * other.real
        ) if isinstance(other, dual) else dual(
            self.real * other,
            self.epsilon * other
        )

    def __rmul__(self, other) -> 'dual':
        return other * self if isinstance(other, dual) else dual(other * self.real, other * self.epsilon)

    def __truediv__(self, other) -> 'dual':
        return dual(
            self.real / other.real,
            (self.epsilon * other.real - self.real * other.epsilon) / other.real**2
        ) if isinstance(other, dual) else dual(
            self.real / other,
            self.epsilon / other
        )

    def __rtruediv__(self, other) -> 'dual':
        return other / self if isinstance(other, dual) else dual(
            other / self.real,
            other * -self.epsilon / self.real**2
        )

    def __floordiv__(self, other) -> 'dual':
        return dual(self.real // other.real) if isinstance(other, dual) else dual(self.real // other)

    def __rfloordiv__(self, other) -> 'dual':
        return other // self if isinstance(other, dual) else dual(other // self.real)

    def __mod__(self, other) -> 'dual':
        return dual(
            self.real % other.real,
            self.epsilon - other.epsilon * (self.real // other.real)
        ) if isinstance(other, dual) else dual(
            self.real % other,
            self.epsilon
        )

    def __rmod__(self, other) -> 'dual':
        return other % self if isinstance(other, dual) else dual(
            other % self.real,
            -self.epsilon * (other // self.real)
        )

    def __pow__(self, other) -> 'dual':
        if isinstance(other, dual):
            c, d = other.as_tuple()
            if c == 0 and d == 0:
                return dual(1)
            a, b = self.as_tuple()
            real = a**c
            return dual(
                real,
                (0 if b == 0 or c == 0 else (b * c * a**(c - 1))) +
                (0 if d == 0 else d * real * M.log(a))
            )
        return dual(1) if other == 0 else dual(self.real**other, self.epsilon * other * self.real**(other - 1))

    def __rpow__(self, other) -> 'dual':
        if isinstance(other, dual):
            return other**self
        real = other**self.real
        return dual(real, self.epsilon * real * M.log(other))

    def __eq__(self, other) -> bool:
        return (
            self.real == other.real and
            self.epsilon == other.epsilon
        ) if isinstance(other, dual) else (
            self.real == other and
            self.epsilon == 0
        )

    def __ne__(self, other) -> bool:
        return (
            self.real != other.real or
            self.epsilon != other.epsilon
        ) if isinstance(other, dual) else (
            self.real != other or
            self.epsilon != 0
        )

    def __ce__(self, other, **kwargs) -> bool:
        return (
            ce(self.real, other.real, **kwargs) and
            ce(self.epsilon, other.epsilon, **kwargs)
        ) if isinstance(other, dual) else (
            ce(self.real, other, **kwargs) and
            ce(self.epsilon, 0, **kwargs)
        )

    def __nce__(self, other, **kwargs) -> bool:
        return (
            nce(self.real, other.real, **kwargs) or
            nce(self.epsilon, other.epsilon, **kwargs)
        ) if isinstance(other, dual) else (
            nce(self.real, other, **kwargs) or
            nce(self.epsilon, 0, **kwargs)
        )

    def __hash__(self) -> int:
        return hash(self.real) + hash(self.epsilon) * HASH_DUAL

    def __reduce__(self):
        return type(self), self.as_tuple()

    def __neg__(self) -> 'dual':
        return dual(-self.real, -self.epsilon)

    def __pos__(self) -> 'dual':
        return dual(+self.real, +self.epsilon)

    def __bool__(self) -> bool:
        return bool(self.real != 0 or self.epsilon != 0)

    def __int__(self) -> int:
        return int(self.real)

    def __float__(self) -> float:
        return float(self.real)

    def __complex__(self) -> complex:
        return complex(self.real)

    def __floor__(self) -> 'dual':
        return dual(M.floor(self.real))

    def __ceil__(self) -> 'dual':
        return dual(M.ceil(self.real))

    def __trunc__(self) -> 'dual':
        return dual(M.trunc(self.real))

    def __round__(self, ndigits: SupportsIndex | None = None) -> 'dual':
        return dual(round(self.real, ndigits))

    def __abs__(self) -> 'dual':
        a, b = self.as_tuple()
        if isinstance(a, complex):
            m = abs(a)
            return dual() if m == 0 else dual(m, (a.conjugate() * b).real / m)
        return dual(abs(a), M.sign(a) * b)

    def __repr__(self) -> str:
        return f'{type(self).__name__}({self.real!r}, {self.epsilon!r})'

    # math functions

    norm = __abs__

    def conjugate(self) -> 'dual':
        return dual(self.real, -self.epsilon)

    def sign(self) -> 'dual':
        a, b = self.as_tuple()
        if isinstance(a, complex):
            m = abs(a)
            if m == 0:
                return dual()
            s = a / m
            return dual(s, (b - s * (s.conjugate() * b).real) / m)
        return dual(M.sign(a))

    def sqrt(self) -> 'dual':
        sqrt = M.sqrt(self.real)
        return dual(sqrt, self.epsilon / (2 * sqrt))

    def cbrt(self) -> 'dual':
        return dual(M.cbrt(self.real), self.epsilon / (3 * M.cbrt(self.real**2)))

    def exp(self) -> 'dual':
        exp = M.exp(self.real)
        return dual(exp, exp * self.epsilon)

    def log(self, base=None) -> 'dual':
        if base is None:
            return dual(M.log(self.real), self.epsilon / self.real)
        elif isinstance(base, dual):
            log_a = M.log(self.real)
            log_c = M.log(base.real)
            return dual(
                log_a / log_c,
                self.epsilon / (self.real * log_c) - (base.epsilon * log_a) / (base.real * log_c**2)
            )
        log_base = M.log(base)
        return dual(M.log(self.real) / log_base, self.epsilon / (log_base * self.real))

    def gamma(self) -> 'dual':
        gamma = M.gamma(self.real)
        return dual(gamma, self.epsilon * gamma * M.digamma(self.real))

    def factorial(self) -> 'dual':
        real = self.real + 1
        gamma = M.gamma(real)
        return dual(gamma, self.epsilon * gamma * M.digamma(real))

    def erf(self) -> 'dual':
        return dual(M.erf(self.real), self.epsilon * (2 / M.sqrt(M.pi) * M.exp(-self.real**2)))

    def erfc(self) -> 'dual':
        return dual(M.erfc(self.real), -self.epsilon * (2 / M.sqrt(M.pi) * M.exp(-self.real**2)))

    # trigonometric functions

    def sin(self) -> 'dual':
        return dual(M.sin(self.real), self.epsilon * M.cos(self.real))

    def cos(self) -> 'dual':
        return dual(M.cos(self.real), -self.epsilon * M.sin(self.real))

    def tan(self) -> 'dual':
        return dual(M.tan(self.real), self.epsilon / M.cos(self.real)**2)

    def csc(self) -> 'dual':
        csc = 1 / M.sin(self.real)
        return dual(csc, -self.epsilon * csc * (M.cos(self.real) / M.sin(self.real)))

    def sec(self) -> 'dual':
        sec = 1 / M.cos(self.real)
        return dual(sec, self.epsilon * sec * M.tan(self.real))

    def cot(self) -> 'dual':
        return dual(M.cos(self.real) / M.sin(self.real), -self.epsilon / M.sin(self.real)**2)

    # inverse trigonometric functions

    def asin(self) -> 'dual':
        return dual(M.asin(self.real), self.epsilon / M.sqrt(1 - self.real**2))

    def acos(self) -> 'dual':
        return dual(M.acos(self.real), -self.epsilon / M.sqrt(1 - self.real**2))

    def atan(self) -> 'dual':
        return dual(M.atan(self.real), self.epsilon / (1 + self.real**2))

    def acsc(self) -> 'dual':
        return dual(M.asin(1 / self.real), -self.epsilon / (abs(self.real) * M.sqrt(self.real**2 - 1)))

    def asec(self) -> 'dual':
        return dual(M.acos(1 / self.real), self.epsilon / (abs(self.real) * M.sqrt(self.real**2 - 1)))

    def acot(self) -> 'dual':
        return dual(M.pi/2 - M.atan(self.real), -self.epsilon / (1 + self.real**2))

    # hyperbolic functions

    def sinh(self) -> 'dual':
        return dual(M.sinh(self.real), self.epsilon * M.cosh(self.real))

    def cosh(self) -> 'dual':
        return dual(M.cosh(self.real), self.epsilon * M.sinh(self.real))

    def tanh(self) -> 'dual':
        return dual(M.tanh(self.real), self.epsilon / M.cosh(self.real)**2)

    def csch(self) -> 'dual':
        csch = 1 / M.sinh(self.real)
        return dual(csch, -self.epsilon * csch * (M.cosh(self.real) / M.sinh(self.real)))

    def sech(self) -> 'dual':
        sech = 1 / M.cosh(self.real)
        return dual(sech, -self.epsilon * sech * M.tanh(self.real))

    def coth(self) -> 'dual':
        return dual(M.cosh(self.real) / M.sinh(self.real), -self.epsilon / M.sinh(self.real)**2)

    # inverse hyperbolic functions

    def asinh(self) -> 'dual':
        return dual(M.asinh(self.real), self.epsilon / M.sqrt(self.real**2 + 1))

    def acosh(self) -> 'dual':
        return dual(M.acosh(self.real), self.epsilon / M.sqrt(self.real**2 - 1))

    def atanh(self) -> 'dual':
        return dual(M.atanh(self.real), self.epsilon / (1 - self.real**2))

    def acsch(self) -> 'dual':
        return dual(M.asinh(1 / self.real), -self.epsilon / (abs(self.real) * M.sqrt(1 + self.real**2)))

    def asech(self) -> 'dual':
        return dual(M.acosh(1 / self.real), -self.epsilon / (self.real * M.sqrt(1 - self.real**2)))

    def acoth(self) -> 'dual':
        return dual(M.atanh(1 / self.real), self.epsilon / (1 - self.real**2))

    # other

    def as_tuple(self):
        return self.real, self.epsilon

    def as_lmatrix(self, n: int = 2):
        return [[self.real if i == j else self.epsilon if (i, j) == (0, 1) else 0 for j in range(n)] for i in range(n)]

    @classmethod
    def from_number(cls, number) -> 'dual':
        return cls(0, number)

    if np is not None:
        # numpy

        def __array__(self, *args, **kwargs):
            return np.array(self.as_lmatrix(), *args, **kwargs)