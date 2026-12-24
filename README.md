# Fastest Run-Length Decoder in Python 3.13

Entry for the make.fun bounty
[u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8).

![bounty](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)
![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/madinzgod/rle-decoder-046114c8/rank.svg)
![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/madinzgod/rle-decoder-046114c8/reward.svg)

`main.py` decodes one run-length encoded line (pairs such as `a3b12c1`)
from the single file in the input directory and writes the decoded
string plus a newline to the matching file in the output directory.

The decoder turns the line into a `struct` format string with one byte
translation (each letter becomes `s`, shifted behind its count), takes
the letters from a second translation, and lets one C `struct.pack`
call expand every run from prebuilt per-letter blocks. No Python loop
touches an individual pair, and nothing beyond the standard library
is imported.
