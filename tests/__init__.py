# This file makes the tests directory a package
# and adds parent directory to Python path

import sys
from pathlib import Path

# Add parent directory to Python path so we can import modules
sys.path.insert(0, str(Path(__file__).parent.parent))
