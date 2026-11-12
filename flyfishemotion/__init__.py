"""Portable emotional decision bias. No provider, network or global session state."""
from .state import State, ValidationError, CORE_AXES, OPTIONAL_AXES

from .facts import FactPolicy, apply_fact_patch

from .compiler import Config, compile_prompt, run, preset, list_presets

from .resources import resource_text, loads

__version__ = '0.1.0'

