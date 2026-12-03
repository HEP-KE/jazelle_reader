"""VAX F-float decoding with validity flags.

The values match the reader's C++ converter (``src/utils/BinaryIO.hpp``,
``vaxToIeeeFloat``) bit for bit. Unlike the C++ converter, which flushes
special patterns to zero, every word also gets a flag so profiling can tell a
true zero from a reserved operand or a small integer.
"""

from __future__ import annotations

import numpy as np

# --- Word flags -------------------------------------------------------------

FLAG_ZERO = 0        # all 32 bits zero
FLAG_VALID = 1       # exponent >= 2: a normal VAX F value
FLAG_DIRTY_ZERO = 2  # exponent 0, sign clear, fraction nonzero (VAX reads it as 0)
FLAG_RESERVED = 3    # exponent 0, sign set: VAX reserved operand
FLAG_TINY = 4        # exponent 1: representable on VAX, flushed to 0 by the reader

FLAG_NAMES = {FLAG_ZERO: "zero", FLAG_VALID: "valid", FLAG_DIRTY_ZERO: "dirty_zero",
              FLAG_RESERVED: "reserved", FLAG_TINY: "tiny"}


def decode_f(words: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Decode little-endian 32-bit words as VAX F-floats.

    Parameters
    ----------
    words : numpy.ndarray
        Words as read little-endian from the file (any integer dtype).

    Returns
    -------
    values : numpy.ndarray of float32
        Decoded values; 0 wherever the reader's converter returns 0.
    flags : numpy.ndarray of uint8
        One of the ``FLAG_*`` codes per word.
    """
    w = np.asarray(words).astype(np.uint32)
    exp_field = w & np.uint32(0x7F80)
    sign = (w & np.uint32(0x8000)) << np.uint32(16)
    exponent = (exp_field.astype(np.int64) - 256).astype(np.uint32) << np.uint32(16)
    mantissa = ((w & np.uint32(0x7F)) << np.uint32(16)) + (w >> np.uint32(16))
    ieee = sign | exponent | mantissa
    valid = exp_field >= 256
    values = np.where(valid, ieee.view(np.float32), np.float32(0)).astype(np.float32)

    flags = np.full(w.shape, FLAG_VALID, dtype=np.uint8)
    flags[exp_field == 128] = FLAG_TINY
    exp_zero = exp_field == 0
    flags[exp_zero & ((w & np.uint32(0x8000)) == 0)] = FLAG_DIRTY_ZERO
    flags[exp_zero & ((w & np.uint32(0x8000)) != 0)] = FLAG_RESERVED
    flags[w == 0] = FLAG_ZERO
    return values, flags
