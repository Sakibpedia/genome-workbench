"""Genome Lab: an integrated genome analysis workbench."""

from .runner import Result, run
from .tools import TOOLS, describe

__all__ = ["Result", "TOOLS", "describe", "run"]
