"""Counts runs of an Express app file: imported modules outlive each run's namespace."""

import itertools

runs = itertools.count()
