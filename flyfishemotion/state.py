"""Validated immutable session values and deterministic discrete-time updates."""
from dataclasses import dataclass, field
from types import MappingProxyType
import math
from .feelings import FEELINGS


class ValidationError(ValueError):
    """Input is outside the versioned public contract."""


CORE_AXES = ('arousal', 'valence', 'tension', 'curiosity', 'empathy', 'impatience')
OPTIONAL_AXES = ('playfulness', 'obsession', 'cruelty', 'shame_sensitivity')
_DEFAULTS = dict(arousal=50, valence=0, tension=0, curiosity=50, empathy=50, impatience=0)


def object_fields(data, allowed, name):
    if not isinstance(data, dict):
        raise ValidationError(f'{name} must be an object')
    unknown = set(data) - set(allowed)
    if unknown:
        raise ValidationError(f'{name}: unknown fields {sorted(unknown, key=str)}')
    return data


def number(value, low, high, name):
    if type(value) not in (int, float) or not low <= value <= high or not math.isfinite(value):
        raise ValidationError(f'{name} must be a finite number in [{low}, {high}], not bool')
    return float(value)


def identifier(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f'{name} must be a nonempty string')
    return value


def axes(data, defaults=True):
    object_fields(data, CORE_AXES + OPTIONAL_AXES, 'axes')
    result = dict(_DEFAULTS) if defaults else {}
    for key, value in data.items():
        result[key] = number(value, -100 if key == 'valence' else 0, 100, key)
    return result


@dataclass(frozen=True)
class State:
    session_id: str = 'default'
    axes: dict = field(default_factory=dict)
    baseline: dict = field(default_factory=dict)
    version: int = 1
    feeling: str = 'neutral'

    def __post_init__(self):
        identifier(self.session_id, 'session_id')
        if not isinstance(self.feeling, str) or self.feeling not in FEELINGS:
            raise ValidationError('unknown feeling; use list_presets()')
        if type(self.version) is not int or self.version != 1:
            raise ValidationError('unsupported state version (expected integer 1)')
        if not isinstance(self.axes, (dict, MappingProxyType)) or not isinstance(self.baseline, (dict, MappingProxyType)):
            raise ValidationError('axes and baseline must be objects')
        current = axes(dict(self.axes))
        base = axes(dict(self.baseline))
        # Optional dimensions default to zero, only when explicitly activated.
        for key in set(current) | set(base):
            current.setdefault(key, 0.0)
            base.setdefault(key, 0.0)
        object.__setattr__(self, 'axes', MappingProxyType(current))
        object.__setattr__(self, 'baseline', MappingProxyType(base))

    @classmethod
    def from_dict(cls, data):
        object_fields(data, ('version', 'session_id', 'axes', 'baseline', 'feeling'), 'state')
        for key in ('axes', 'baseline'):
            if key in data:
                axes(data[key])
        return cls(**data)

    def to_dict(self):
        return dict(version=self.version, session_id=self.session_id, feeling=self.feeling,
                    axes=dict(self.axes), baseline=dict(self.baseline))

    def update(self, deltas=None, *, decay=0.1):
        """One explicit tick: clamp(baseline + (old-baseline)*(1-decay) + delta)."""
        decay = number(decay, 0, 1, 'decay')
        deltas = {} if deltas is None else deltas
        object_fields(deltas, CORE_AXES + OPTIONAL_AXES, 'deltas')
        checked = {k: number(v, -1e100, 1e100, k) for k, v in deltas.items()}
        result = {}
        for key in set(self.axes) | set(checked):
            base = self.baseline.get(key, 0)
            value = base + (self.axes.get(key, 0) - base) * (1 - decay) + checked.get(key, 0)
            result[key] = max(-100 if key == 'valence' else 0, min(100, value))
        return State(self.session_id, result, dict(self.baseline), feeling=self.feeling)
