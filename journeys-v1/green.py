import ctypes as C
import numpy as np
from pathlib import Path
from functools import lru_cache


@lru_cache(None)
def flora(name, lod=2, height=1.0, winter=False, seed=7):
    lib = C.CDLL(str(Path(__file__).with_name("libsprig.so").resolve()))
    ptr = C.c_void_p
    lib.grow.argtypes = [
        C.c_char_p,
        C.c_int,
        C.c_int,
        C.c_float,
        C.c_int,
        ptr,
        ptr,
        ptr,
    ]
    lib.grow.restype = ptr
    lib.release.argtypes = [ptr]
    lib.release.restype = None
    count = (C.c_int * 2)()
    vs = C.POINTER(C.c_float)()
    fs = C.POINTER(C.c_int)()
    h = lib.grow(
        name.encode(), lod, seed, height, winter, count, C.byref(vs), C.byref(fs)
    )
    if not h:
        raise ValueError("invalid specimen")
    try:
        v = np.ctypeslib.as_array(vs, shape=(count[0], 10)).copy()
        f = np.ctypeslib.as_array(fs, shape=(count[1], 4)).copy()
    finally:
        lib.release(h)
    return v, f
