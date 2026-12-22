"""Resolve defaults separately from mandatory constraints."""
import copy
import harnesses as h


def merge(left, right):
    result = copy.deepcopy(left)
    for key, value in right.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = merge(result[key], value)
        else:
            result[key] = copy.deepcopy(value)
    return result


def get_path(value, path):
    for key in path.split('.'):
        if not isinstance(value, dict) or key not in value:
            raise h.Error('policy requires a resolved value: ' + path)
        value = value[key]
    return value


def resolve(layers):
    """Layers contain defaults and constraints; a later default never erases a rule.

    Constraints: {path, allowed? / minimum? / maximum? / equals? / includes?}.
    The model resolves nuanced policy; this enforces measurable requirements only.
    """
    result, rules = {}, []
    for layer in layers:
        result = merge(result, layer.get('defaults', {}))
        rules.extend(layer.get('constraints', []))
    for rule in rules:
        allowed = {'path', 'allowed', 'equals', 'minimum', 'maximum', 'includes'}
        if set(rule) - allowed or not (set(rule) - {'path'}):
            raise h.Error('unsupported mandatory policy constraint')
        if any(key in rule and not isinstance(rule[key], list) for key in ('allowed', 'includes')):
            raise h.Error('policy allowed/includes constraints must be arrays')
        actual = get_path(result, rule['path'])
        okay = ('allowed' not in rule or actual in rule['allowed'])
        okay &= 'equals' not in rule or actual == rule['equals']
        okay &= 'minimum' not in rule or actual >= rule['minimum']
        okay &= 'maximum' not in rule or actual <= rule['maximum']
        okay &= 'includes' not in rule or set(rule['includes']) <= set(actual)
        if not okay:
            raise h.Error('effective policy violates mandatory constraint: ' + rule['path'])
    return result
