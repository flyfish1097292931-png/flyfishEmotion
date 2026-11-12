"""Executed host callback smoke; NOT an LLM or bilingual generation-quality test.

Run from repository root: python3 -m examples.callback_demo
After isolated install, these imports also work in your own application.
"""
from flyfishemotion import Config, preset, run


def callback(prompt):
    # Replace this function body with YOUR synchronous SDK/HTTP/model call.
    # Return its textual answer. Do not execute generated text as host code.
    assert 'Strong voice is not strong evidence' in prompt
    assert 'uncertainty' in prompt
    return 'callback executed; academic control received (no LLM called)'


def main():
    config = Config(state=preset('anxiety', session_id='callback-demo'), adapter='academic', language='en')
    print(run(config, 'Explain $y=ax$ with limitations.', callback))


if __name__ == '__main__':
    main()
