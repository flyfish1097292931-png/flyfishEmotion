"""Strict JSON I/O and allowlisted, wheel-safe portable resources."""
import json
from importlib.resources import files
from .state import ValidationError

RESOURCES = ('SKILL.md', 'PROTOCOL.md', 'PROTOCOL.zh-CN.md')


def loads(text):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValidationError(f'duplicate JSON key: {key}')
            result[key] = value
        return result
    def constant(value):
        raise ValidationError(f'nonfinite JSON constant: {value}')
    try:
        return json.loads(text, object_pairs_hook=pairs, parse_constant=constant)
    except (ValueError, OverflowError) as exc:
        raise ValidationError(str(exc)) from exc


def resource_text(name='SKILL.md'):
    if name not in RESOURCES:
        raise ValidationError(f'resource must be one of {RESOURCES}')
    return files('flyfishemotion').joinpath('portable', name).read_text(encoding='utf-8')
