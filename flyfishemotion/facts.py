"""Structured fact patches, not a verifier for model-produced prose."""
from dataclasses import dataclass
import json
from .state import ValidationError, object_fields, identifier


def json_copy(value):
    """Validate JSON types recursively; reject nonfinite numbers and non-string keys."""
    def check(item):
        if item is None or type(item) in (str, bool, int):
            return
        if type(item) is float:
            import math
            if math.isfinite(item):
                return
        elif type(item) is list:
            for child in item:
                check(child)
            return
        elif type(item) is dict and all(type(k) is str for k in item):
            for child in item.values():
                check(child)
            return
        raise ValidationError('facts must contain only finite JSON values with string keys')
    check(value)
    return json.loads(json.dumps(value, allow_nan=False))


def field_ids(values, name):
    if not isinstance(values, (list, tuple)):
        raise ValidationError(f'{name} must be a list of field IDs')
    for value in values:
        identifier(value, name)
    if len(set(values)) != len(values):
        raise ValidationError(f'{name} contains duplicate IDs')
    return tuple(values)


@dataclass(frozen=True)
class FactPolicy:
    mode: str = 'preserve'
    source_id: str = 'main'
    branch_id: str = ''
    scope: str = ''
    output_label: str = ''
    allowed_fields: tuple = ()
    locked_fields: tuple = ()
    version: int = 1

    def __post_init__(self):
        if type(self.version) is not int or self.version != 1:
            raise ValidationError('unsupported fact policy version')
        if self.mode not in ('preserve', 'subjective', 'branch'):
            raise ValidationError('mode must be preserve, subjective or branch')
        identifier(self.source_id, 'source_id')
        for key in ('branch_id', 'scope', 'output_label'):
            if not isinstance(getattr(self, key), str):
                raise ValidationError(f'{key} must be a string')
        for key in ('allowed_fields', 'locked_fields'):
            object.__setattr__(self, key, field_ids(getattr(self, key), key))
        if set(self.allowed_fields) & set(self.locked_fields):
            raise ValidationError('allowed_fields overlap locked_fields')
        if self.mode == 'branch':
            identifier(self.branch_id, 'branch_id')
            identifier(self.output_label, 'output_label')
            if self.branch_id == self.source_id or not self.allowed_fields:
                raise ValidationError('branch needs distinct branch_id and explicit allowed_fields')
            if self.scope not in ('fiction', 'counterfactual', 'toy-model'):
                raise ValidationError('branch scope must be fiction, counterfactual or toy-model')
        elif self.branch_id or self.scope or self.output_label or self.allowed_fields:
            raise ValidationError('branch metadata is only valid in branch mode')

    @classmethod
    def from_dict(cls, data):
        object_fields(data, cls.__dataclass_fields__, 'fact_policy')
        return cls(**data)

    def to_dict(self):
        return {key: list(value) if isinstance(value, tuple) else value
                for key, value in self.__dict__.items()}


def apply_fact_patch(facts, patch, policy=None, *, beliefs=None):
    """Validate first, then apply flat field-ID replacements to a deep COPY."""
    policy = FactPolicy() if policy is None else policy
    if not isinstance(policy, FactPolicy):
        raise ValidationError('policy must be FactPolicy')
    if not isinstance(facts, dict) or not isinstance(patch, dict):
        raise ValidationError('facts and patch must be objects keyed by flat field IDs')
    world, changes = json_copy(facts), json_copy(patch)
    for key in world:
        identifier(key, 'fact field ID')
    declared = set(policy.allowed_fields) | set(policy.locked_fields)
    if declared - set(world):
        raise ValidationError('policy names unknown fact field IDs')
    if changes and policy.mode != 'branch':
        raise ValidationError(f'{policy.mode} rejects world fact changes')
    if set(changes) - set(policy.allowed_fields):
        raise ValidationError('patch contains unknown, locked or out-of-scope fields')
    attributed = {} if beliefs is None else json_copy(beliefs)
    if not isinstance(attributed, dict):
        raise ValidationError('beliefs must be an object keyed by attributed viewpoint')
    if attributed and policy.mode != 'subjective':
        raise ValidationError('beliefs require subjective mode')
    for person, values in attributed.items():
        identifier(person, 'belief attribution')
        if not isinstance(values, dict) or set(values) - set(world):
            raise ValidationError('beliefs must reference known fact field IDs')
    world.update(changes)
    return dict(mode=policy.mode, source_id=policy.source_id, branch_id=policy.branch_id,
                scope=policy.scope, output_label=policy.output_label, facts=world,
                beliefs=attributed, applied_patch=changes)
