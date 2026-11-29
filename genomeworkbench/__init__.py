"""Genome Lab: an integrated genome analysis workbench."""

from .runner import Result, run
from .tools import TOOLS, describe

__version__ = "1.4.0"

__all__ = ["Result", "TOOLS", "__version__", "describe", "run"]
