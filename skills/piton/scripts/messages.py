"""Translate CLI diagnostics without changing record values or checker predicates."""

import json
from contextvars import ContextVar
from functools import lru_cache, wraps
from pathlib import Path


_LANGUAGE = ContextVar('piton_message_language', default='zh')


@lru_cache(maxsize=1)
def english_messages():
    return json.loads(Path(__file__).with_name('messages.en.json').read_text(encoding='utf-8'))


def use_language(lang):
    _LANGUAGE.set(lang)


def localized_cli(run):
    bundled_locales = Path(__file__).resolve().parents[1] / 'assets' / 'locales'
    has_en = (bundled_locales / 'en.json').is_file()
    has_zh = (bundled_locales / 'zh.json').is_file()
    default = 'zh' if (has_zh and not has_en) else 'en'

    @wraps(run)
    def localized(*args, **kwargs):
        token = _LANGUAGE.set(default)
        try:
            return run(*args, **kwargs)
        finally:
            _LANGUAGE.reset(token)
    return localized


def tr(template, *values):
    if _LANGUAGE.get() == 'en':
        template = english_messages().get(template, template)
    return template.format(*values) if values else template
