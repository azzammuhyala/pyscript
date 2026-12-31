from .string import normstr

import os

def getcwd() -> str:
    try:
        return os.getcwd()
    except:
        return '.'

def abspath(path: str) -> str:
    try:
        return os.path.abspath(path)
    except:
        return path

def fspath(path: str) -> str:
    try:
        return normstr(os.fspath(path))
    except:
        return normstr(path)

def base(path: str) -> str:
    return os.path.splitext(os.path.basename(path))[0]

def extension(path: str) -> str:
    return os.path.splitext(path)[1]

def normpath(*paths: str, absolute: bool = True) -> str:
    path = os.path.normpath(os.path.sep.join(map(fspath, paths)))
    if absolute:
        path = abspath(path)
    return os.path.normcase(path)