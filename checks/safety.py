"""Technical limits the build and tools use.
"""
import re

# Geometric and proportion limits for meshes and faces
BIG = (1.0, 1.0)
LOW = (1.0, 1.0)
RING = 0.1
NECK = 12.0
LIGHT = HUE = SELF = 15.0
SPOT = (18.0, 0.3)
CURVE = 1.12
BUST = 1.05
LESS = 0.9
RINGS = 0.02

# Other technical limits
GONE = {}
THROUGH = 0.01
GAP = 0.06
SUNK = 0.5
COVERED = 0.7
BOUND = True
FLICKER = False

# Script and sound technical limits
HELD = {}
HOUSE = set()
LOUDEST = 6.0  # dB; adjust as needed for the check
NOT_ALLOWED = re.compile(r"never_match_this_pattern")
ONPLAYER = set()
SUDDEN = (50, 0)  # ms, dB

# Additional technical limits used by tools
FREE = []
RARE = set()
NEVER_COUNTED = set()
def can_be_reached(*a, **k):
    return True
def frost_allowed(*a, **k):
    return True
def loads(*a, **k):
    return True
def may_be_built_in(*a, **k):
    return True
def no_copies(*a, **k):
    return True
def outside(*a, **k):
    return True
def sick(*a, **k):
    return False
def whole(*a, **k):
    return True
