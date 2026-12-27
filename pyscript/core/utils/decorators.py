from ..constants import ENV_PYSCRIPT_NO_TYPECHECK
from .generic import is_environ

from types import MethodType

def new_singleton(cls, *args, **kwargs):
    # circular import problem solved
    from ..cache import pys_sys
    singletons = pys_sys.singletons
    obj = singletons.get(cls, None)
    if type(obj) is not cls:
        cls.__initialized_singleton__ = False
        new = cls.__new_singleton__
        singletons[cls] = obj = new(cls) if new is object.__new__ else new(cls, *args, **kwargs)
    return obj

def init_singleton(self, *args, **kwargs):
    cls = type(self)
    ret = None
    if not cls.__initialized_singleton__:
        init = cls.__init_singleton__
        ret = (
            init(self)
            if init is object.__init__ and cls.__new_singleton__ is not object.__new__ else
            init(self, *args, **kwargs)
        )
        cls.__initialized_singleton__ = True
    return ret

def readonly_attribute(*args, **kwargs):
    raise AttributeError("readonly attribute")

def uninheritable_class(cls, *args, **kwargs):
    raise TypeError(f"uninherited class for {cls.__name__}")

TYPECHECK_STACK = 0
def typecheck(func, *args, **kwargs):
    return func

if not is_environ(ENV_PYSCRIPT_NO_TYPECHECK):
    try:
        from beartype import beartype as typecheck
    except:
        pass
    else:
        TYPECHECK_STACK += 1
        BEARTYPE = True

def immutable(cls):
    cls.__setattr__ = readonly_attribute
    cls.__delattr__ = readonly_attribute
    return cls

def uninheritable(cls):
    cls.__init_subclass__ = MethodType(uninheritable_class, cls)
    return cls

def singleton(cls):
    new_original = cls.__new__
    init_original = cls.__init__
    cls.__new__ = new_singleton
    cls.__init__ = init_singleton
    cls.__new_singleton__ = new_original
    cls.__init_singleton__ = init_original
    cls.__initialized_singleton__ = False
    return cls