"""Genome Lab: an integrated genome analysis workbench."""

from .runner import Result, run
from .tools import TOOLS, describe

__version__ = "1.5.1"

__all__ = ["Result", "TOOLS", "__version__", "describe", "run"]
