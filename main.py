"""Fastest run-length decoder for the make.fun bounty.

Two byte translations split the input line (pairs like a3b12c1) into the
planes the decoder needs. Turning every letter into the struct type
character 's' gives s3s12s1; dropping the first character and appending
's' shifts each 's' behind its count, producing the struct format
3s12s1s. Deleting the digits leaves the letters, in pair order.

Each format item then takes one argument: a 32768-letter block of that
pair's letter, gathered by itemgetter in C. pack copies only the first
count bytes of each block, so one C pack call expands every run at
once. A count above 32768 would pad its run with NUL bytes, which
decoded text can never contain, so that case is detected and redone
with blocks as long as the whole answer.
"""

# itemgetter and pack are the very objects operator and struct re-export;
# importing the C modules directly skips loading those two Python wrapper
# modules, which costs about a millisecond of cold start.
from _operator import itemgetter
from _struct import pack
from os import (
    O_CREAT,
    O_RDONLY,
    O_TRUNC,
    O_WRONLY,
    _exit,
    environ,
    listdir,
    open as open_fd,
    read,
    writev,
)

input_dir = environ.get("MAKEFUN_INPUT_DIR", "/input")
output_dir = environ.get("MAKEFUN_OUTPUT_DIR", "/output")

name = listdir(input_dir)[0]
# At most 100,000 pairs of at most 8 bytes, so one 1 MiB read holds the line.
data = read(open_fd(input_dir + "/" + name, O_RDONLY), 1048576)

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

writev(
    open_fd(output_dir + "/" + name[:-3] + ".out", O_WRONLY | O_CREAT | O_TRUNC, 0o644),
    [result, b"\n"],
)

_exit(0)
