#!/usr/bin/env python3
"""Returns true/false (JSON) whether the given path exists."""
import os
import sys

print("true" if os.path.exists(sys.argv[1]) else "false")
