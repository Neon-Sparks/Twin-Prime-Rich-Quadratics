"""Lets the programs in software/ and panel/ find each other and the project folders.

ROOT is the project folder (the one holding results/, logs/, research/). LAB is the earlier prime project, whose
checked single-quadratic tools (class numbers, proven intervals) twin_verify.py borrows; nothing else needs it.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(ROOT, "results")
LOGS = os.path.join(ROOT, "logs")
LAB = os.environ.get("PRIMES_LAB", r"A:\primes")

for _name in ("software", "panel"):
    _dir = os.path.join(ROOT, _name)
    if os.path.isdir(_dir) and _dir not in sys.path:
        sys.path.insert(1, _dir)
