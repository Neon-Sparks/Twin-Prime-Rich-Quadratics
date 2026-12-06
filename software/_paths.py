"""Lets the programs in software/ and panel/ find each other and the project folders.

ROOT is the project folder (the one holding results/, logs/, research/).
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(ROOT, "results")
LOGS = os.path.join(ROOT, "logs")

for _name in ("software", "panel"):
    _dir = os.path.join(ROOT, _name)
    if os.path.isdir(_dir) and _dir not in sys.path:
        sys.path.insert(1, _dir)
