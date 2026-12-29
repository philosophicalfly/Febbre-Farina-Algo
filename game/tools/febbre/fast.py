"""The native part of the generator (native/): the same work in C, many times faster. `LIB` is None where there is no
library for this machine, or with FEBBRE_NATIVE=0; the Python code then does it all, with the same result."""
import ctypes
import gzip
import os
import platform
import sys

import numpy as np

# in the order of the enum in native/search.c
MOTIFS = ("hairpin", "square", "medium", "sweeper", "kink", "chicane", "esses", "double", "tightening", "opening", "bay")


def library():
    system, suffix = {"darwin": ("macos", "dylib"), "win32": ("windows", "dll")}.get(sys.platform, ("linux", "so"))
    machine = platform.machine().lower()
    machine = {"arm64": "aarch64", "amd64": "x86_64"}.get(machine, machine)
    if os.environ.get("FEBBRE_NATIVE") == "0":
        return None
    try:
        lib = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), "native", "bin", "%s-%s.%s" % (system, machine, suffix)))
    except OSError:
        return None
    pointer, whole, real = ctypes.c_void_p, ctypes.c_int64, ctypes.c_double
    small, single = ctypes.c_int32, ctypes.c_float
    for name, result, takes in (
            ("febbre_search_room", ctypes.c_size_t, []),
            ("febbre_search", small, [pointer] * 5),
            ("febbre_shade", None, [pointer, whole] + [pointer] * 6),
            ("febbre_pack", None, [pointer, whole] + [pointer] * 3),
            ("febbre_in_view", None, [pointer, whole, pointer, small, pointer, real] + [single] * 5 + [pointer] * 2),
            ("febbre_intrusions", whole, [pointer, whole, whole, pointer]),
            ("febbre_beside_road", None, [pointer, small, pointer, small, pointer, small, real, real] + [pointer] * 5),
            ("febbre_grid", None, [pointer] * 5 + [small, small, whole] + [pointer] * 6),
            ("febbre_splat", None, [pointer, whole, whole, pointer, whole, real, real, real]),
            ("febbre_stand", None, [pointer, pointer, whole, real, real, real, pointer, pointer]),
            ("febbre_clear", small, [pointer] * 4 + [whole] + [real] * 8),
            ("libdeflate_alloc_compressor", pointer, [small]),
            ("libdeflate_free_compressor", None, [pointer]),
            ("libdeflate_gzip_compress_bound", ctypes.c_size_t, [pointer, ctypes.c_size_t]),
            ("libdeflate_gzip_compress", ctypes.c_size_t, [pointer, pointer, ctypes.c_size_t, pointer, ctypes.c_size_t])):
        call = getattr(lib, name)  # not there: bin/ is older than the C, see native/build.sh
        call.restype, call.argtypes = result, takes
    return lib


LIB = library()


def numbers(*arrays, kind=float):
    """Arrays as the library wants them: of one kind of number and without gaps. Hand them over as `array.ctypes`, which
    keeps the array alive for the call; its bare address does not."""
    return [np.ascontiguousarray(a, kind) for a in arrays]


def pack(data):
    """gzip.compress(data, 1): other bytes, but the same data and a little smaller."""
    if LIB is None:
        return gzip.compress(data, 1)
    data = np.frombuffer(data, np.uint8)
    packer = LIB.libdeflate_alloc_compressor(1)
    out = np.empty(LIB.libdeflate_gzip_compress_bound(packer, len(data)), np.uint8)
    size = LIB.libdeflate_gzip_compress(packer, data.ctypes, len(data), out.ctypes, len(out))
    LIB.libdeflate_free_compressor(packer)
    return out[:size].tobytes()


class Mark(ctypes.Structure):
    """How many numbers the dice have drawn, and the unused half of the last one."""
    _fields_ = [("count", ctypes.c_uint64), ("has_half", ctypes.c_int32), ("half", ctypes.c_uint32)]


class Plan(ctypes.Structure):
    _fields_ = [(name, ctypes.c_double) for name in ("shrink", "min_r", "apart", "near_x", "hard_radius", "hard_under", "window", "closes", "race")] + [
        (name, ctypes.c_int32) for name in ("eight", "musts", "rests")] + [("must", ctypes.c_int32 * 8), ("rest", ctypes.c_int32 * 8)]


def search(rng, eight, race, must, rest, **rules):
    """Which try of algo_tracks.search wins: the dice before it and after the last try, as states of `rng`; None if that
    is for Python to find out (no library, no lap found, or a decision too close to call)."""
    if LIB is None:
        return None
    plan = Plan(eight=eight, race=race, musts=len(must), rests=len(rest), **rules)
    for k, name in enumerate(must):
        plan.must[k] = MOTIFS.index(name)
    for k, name in enumerate(rest):
        plan.rest[k] = MOTIFS.index(name)
    before = rng.bit_generator.state
    words = [word for key in ("state", "inc") for word in divmod(before["state"][key], 1 << 64)]
    won, end = Mark(0, before["has_uint32"], before["uinteger"]), Mark()
    room = ctypes.create_string_buffer(LIB.febbre_search_room())
    if LIB.febbre_search(ctypes.byref(plan), (ctypes.c_uint64 * 4)(*words), ctypes.byref(won), ctypes.byref(end), room) != 1:
        return None
    return [advanced(before, mark) for mark in (won, end)]


def advanced(state, mark):
    bits = np.random.PCG64()
    bits.state = state
    bits.advance(mark.count)
    return dict(bits.state, has_uint32=mark.has_half, uinteger=mark.half)


class Clearance(ctypes.Structure):
    _fields_ = [(name, ctypes.c_void_p) for name in ("pos", "hw", "fwd", "first", "samples", "low", "high", "by_road")] + [
        ("lo", ctypes.c_double * 2)] + [(name, ctypes.c_double) for name in ("square", "cell", "half", "drive")] + [
        (name, ctypes.c_int64) for name in ("wide", "deep", "cells_wide", "cells_deep")]
