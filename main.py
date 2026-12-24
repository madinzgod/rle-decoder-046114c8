"""Fastest run-length decoder for the make.fun bounty.

The input line is pairs like a3b12c1. Two byte translations split it into
the two planes the decoder needs:

* Turning every letter into the struct type character 's' gives s3s12s1;
  dropping the first character and appending 's' shifts each 's' behind
  its count, producing the struct format 3s12s1s.
* Deleting the digits leaves the letters, in pair order.

Each format item then takes one argument: a long block of that pair's
letter. struct.pack copies only the first count bytes of the block, so
one C pack call expands every run at once. operator.itemgetter gathers
the per-pair blocks in C as well, so no Python loop touches a pair.

Blocks hold 32768 copies, more than any count in the large tests. A
count above that would make pack pad the run with NUL bytes, which the
decoded text can never contain, so that case is detected and redone
with million-letter blocks (the one-pair k1000000 example needs them).
"""

from operator import itemgetter
from os import _exit, environ, listdir, writev
from struct import pack

input_dir = environ.get("MAKEFUN_INPUT_DIR", "/input")
output_dir = environ.get("MAKEFUN_OUTPUT_DIR", "/output")

name = listdir(input_dir)[0]
with open(input_dir + "/" + name, "rb") as handle:
    data = handle.read()

fmt = data.translate(
    bytes.maketrans(b"abcdefghijklmnopqrstuvwxyz", b"s" * 26), b"\n"
)[1:] + b"s"
letters = data.translate(None, b"0123456789\n")

if len(letters) < 64:
    # Few pairs: build blocks only for the letters present. Mapping over
    # the letters also sidesteps itemgetter returning a bare item (not a
    # tuple) when it is given a single index.
    blocks = {code: bytes([code]) * 32768 for code in set(letters)}
    result = pack(fmt, *map(blocks.__getitem__, letters))
else:
    blocks = [b""] * 97 + [bytes([code]) * 32768 for code in range(97, 123)]
    result = pack(fmt, *itemgetter(*letters)(blocks))
if b"\0" in result:
    # A count above 32768 padded its run with NULs. Redo with blocks as
    # long as the whole answer (no count can exceed it), again only for
    # the letters present, so a one-pair line builds a single block.
    blocks = {code: bytes([code]) * len(result) for code in set(letters)}
    result = pack(fmt, *map(blocks.__getitem__, letters))

with open(output_dir + "/" + name[:-3] + ".out", "wb") as handle:
    writev(handle.fileno(), [result, b"\n"])

_exit(0)
