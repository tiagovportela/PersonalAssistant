"""Takes hidden text out of what the layer hands Claude, and out of what Claude sends back.

Text that a person doesn't see but a model reads is how instructions get planted in a README, a commit
message or a chat message: HTML comments, and Unicode characters with no visible form (zero-width and
direction marks, the tag block, variation selectors). The layer removes them from every tool result and
from every write's arguments, and says how many it removed, so I can go and look. It errs towards
removing too much: an emoji may lose its colour variant or a joined emoji may come apart.
"""

import re

HTML_COMMENT = re.compile(r"<!--.*?(?:-->|\Z)", re.S)
INVISIBLE = re.compile(
    "[­͏؜ᅟᅠ឴឵᠋-᠏​-‏‪-‮⁠-⁯ㅤ"
    "︀-️﻿ﾠ￹-￻\U0001d173-\U0001d17a\U000e0000-\U000e0fff]")


def clean_text(text, counts=None):
    """The text without HTML comments and invisible characters. `counts` collects how many went."""
    if not text or not isinstance(text, str):
        return text
    text, comments = HTML_COMMENT.subn("", text)
    text, invisible = INVISIBLE.subn("", text)
    if counts is not None:
        counts["html_comments"] = counts.get("html_comments", 0) + comments
        counts["invisible_characters"] = counts.get("invisible_characters", 0) + invisible
    return text


def clean(node, counts=None):
    """The same, for every string inside a JSON-like value (dict keys are the layer's own, and stay)."""
    if isinstance(node, str):
        return clean_text(node, counts)
    if isinstance(node, list):
        return [clean(item, counts) for item in node]
    if isinstance(node, dict):
        return {key: clean(value, counts) for key, value in node.items()}
    return node


def removed(counts):
    """What to tell Claude and me, or None when nothing was hidden."""
    found = {k: v for k, v in (counts or {}).items() if v}
    return found or None
