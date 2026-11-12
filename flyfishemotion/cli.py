"""CLI: explicit input files, stdout output, no automatic persistence or networking."""
import argparse
from dataclasses import replace
import json
from pathlib import Path
import sys
from . import __version__
from .state import State, ValidationError
from .compiler import Config, compile_prompt, list_presets, preset, LANGUAGES
from .facts import apply_fact_patch
from .resources import loads, resource_text, RESOURCES


def read_json(path):
    return loads(Path(path).read_text(encoding='utf-8'))


def emit(data):
    print(json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False))


def main(argv=None):
    parser = argparse.ArgumentParser(prog='flyfishemotion', description='flyfishEmotion portable decision-bias compiler (experimental; not a sandbox).')
    parser.add_argument('--version', action='version', version=__version__)
    commands = parser.add_subparsers(dest='command', required=True)
    validate = commands.add_parser('validate', help='Validate a config JSON file')
    validate.add_argument('config')
    compile_cmd = commands.add_parser('compile', help='Compile a provider-neutral prompt to stdout')
    compile_cmd.add_argument('config')
    tasks = compile_cmd.add_mutually_exclusive_group(required=True)
    tasks.add_argument('--task')
    tasks.add_argument('--task-file')
    compile_cmd.add_argument('--language', choices=LANGUAGES, help='Override output/control language')
    update = commands.add_parser('update', help='Update state JSON; emits NEW state')
    update.add_argument('state')
    update.add_argument('--deltas', help='JSON object file of explicit axis deltas')
    update.add_argument('--decay', type=float, default=0.1)
    p = commands.add_parser('preset', help='Emit a named state; omission lists choices')
    p.add_argument('name', nargs='?')
    p.add_argument('--session-id', default='default')
    facts = commands.add_parser('facts', help='Validate/apply a structured fact patch to a COPY')
    facts.add_argument('config')
    facts.add_argument('--patch', required=True)
    facts.add_argument('--beliefs', help='Subjective-only attributed beliefs JSON file')
    resource = commands.add_parser('resource', help='Print bundled standalone protocol/skill')
    resource.add_argument('name', choices=RESOURCES, nargs='?', default='SKILL.md')
    args = parser.parse_args(argv)
    try:
        if args.command == 'validate':
            cfg = Config.from_dict(read_json(args.config))
            emit({'valid': True, 'version': cfg.version, 'adapter': cfg.adapter, 'language': cfg.language})
        elif args.command == 'compile':
            cfg = Config.from_dict(read_json(args.config))
            if args.language:
                cfg = replace(cfg, language=args.language)
            task = Path(args.task_file).read_text(encoding='utf-8') if args.task_file else args.task
            print(compile_prompt(cfg, task), end='')
        elif args.command == 'update':
            state = State.from_dict(read_json(args.state))
            emit(state.update(read_json(args.deltas) if args.deltas else {}, decay=args.decay).to_dict())
        elif args.command == 'preset':
            emit(preset(args.name, session_id=args.session_id).to_dict() if args.name else list_presets())
        elif args.command == 'facts':
            cfg = Config.from_dict(read_json(args.config))
            emit(apply_fact_patch(cfg.facts, read_json(args.patch), cfg.fact_policy,
                                  beliefs=read_json(args.beliefs) if args.beliefs else None))
        elif args.command == 'resource':
            print(resource_text(args.name), end='')
        return 0
    except (ValidationError, OSError, UnicodeError) as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
