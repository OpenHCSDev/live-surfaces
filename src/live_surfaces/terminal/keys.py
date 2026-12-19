"""Named terminal keys and backslash escapes, shared by model panes and native controls."""

import re


# Tool formats can carry escapes literally; decode names before backslash escapes so
# an escaped '<' still types a literal bracket rather than starting a named key.
ESCAPE = re.compile(r"\\(?:((?i:esc)|[nrte\\])|x([0-9a-fA-F]{2})|u([0-9a-fA-F]{4})|([01][0-7]{2}))")
KEYS = {"n": "\n", "r": "\r", "t": "\t", "e": "\x1b", "esc": "\x1b", "\\": "\\"}
NAMED = re.compile(r"<(esc|cr|enter|return|tab|bs|c-[a-z])>", re.IGNORECASE)
NAMES = {"esc": "\x1b", "cr": "\r", "enter": "\r", "return": "\r", "tab": "\t", "bs": "\x7f"}


def named(found: re.Match) -> str:
    """The key a name in angle brackets stands for; `c-x` is Ctrl with that letter."""
    name = found[1].lower()
    return NAMES[name] if name in NAMES else chr(ord(name[-1]) - ord("a") + 1)


def escaped(found: re.Match) -> str:
    """The key a backslash escape stands for."""
    key, hexadecimal, unicode, octal = found.groups()
    if key:
        return KEYS[key.lower()]
    return chr(int(octal, 8)) if octal else chr(int(hexadecimal or unicode, 16))


def typed(text: str) -> str:
    """`text` with each key name and backslash escape replaced by its key: <Esc>, <CR>, <Enter>,
    <Return>, <Tab>, <BS> and <C-letter> in either case; \\n and \\r Enter, \\t Tab, \\e and \\esc
    Escape, \\xHH, \\uHHHH and octal \\033 that character, and \\\\ one backslash. Any other backslash
    or bracket stays."""
    return ESCAPE.sub(escaped, NAMED.sub(named, text))
