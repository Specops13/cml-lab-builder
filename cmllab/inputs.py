"""Lab inputs (3.5.0): values a lab needs from the student's own network, such as the IP address of an ISE VM that runs
outside CML. A lab declares them under `inputs:` (schema.Input). `{{NAME}}` anywhere in the lab's text (node configs,
task, steps, checks, solution, hints) is replaced with the student's saved value, or the input's default until one is
saved. In check regexes (`match`, `absent`) the value is inserted regex-escaped.

Values are saved per lab in the data folder (lab_inputs.json) from Lab settings on the lab page or `cmllab inputs`.
A lab with a required input that has no saved value is not built (the default is only an example)."""
from __future__ import annotations

import json
import re
import threading
from pathlib import Path

from .schema import Lab

TOKEN = re.compile(r"\{\{([A-Z][A-Z0-9_]{0,31})\}\}")
_REGEX_KEYS = ("match", "absent")
_lock = threading.Lock()


class InputError(ValueError):
    pass


def _file() -> Path:
    from .history import data_dir
    return data_dir() / "lab_inputs.json"


def _load() -> dict[str, dict[str, str]]:
    try:
        d = json.loads(_file().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    if not isinstance(d, dict):
        return {}
    return {k: {n: str(v) for n, v in vals.items()} for k, vals in d.items() if isinstance(vals, dict)}


def saved(lab_id: str) -> dict[str, str]:
    """The values the student saved for this lab (may be empty)."""
    return _load().get(lab_id, {})


def effective(lab: Lab, values: dict[str, str] | None = None) -> dict[str, str]:
    """Value per input: the saved one, else the default."""
    vals = saved(lab.id) if values is None else values
    return {i.name: (vals.get(i.name) or i.default) for i in lab.inputs}


def missing(lab: Lab) -> list[str]:
    """Labels of required inputs without a saved value."""
    vals = saved(lab.id)
    return [i.label for i in lab.inputs if i.required and not vals.get(i.name)]


def describe(lab: Lab) -> list[dict]:
    """The inputs for the lab page: name, label, help, pattern, default and the saved value ('' if none)."""
    vals = saved(lab.id)
    return [{"name": i.name, "label": i.label, "help": i.help, "pattern": i.pattern, "default": i.default,
             "required": i.required, "value": vals.get(i.name, "")} for i in lab.inputs]


def save(lab: Lab, values: dict[str, str]) -> dict[str, str]:
    """Validate and store the student's values (an empty value clears it). Returns the saved values."""
    known = {i.name: i for i in lab.inputs}
    clean: dict[str, str] = {}
    for name, raw in values.items():
        if name not in known:
            raise InputError(f"{lab.id} has no input {name}")
        v = str(raw).strip()
        if not v:
            continue
        if len(v) > 200 or "\n" in v or "{{" in v:
            raise InputError(f"{known[name].label}: not a valid value")
        if known[name].pattern and not re.fullmatch(known[name].pattern, v):
            raise InputError(f"{known[name].label}: {v!r} is not valid"
                             + (f" ({known[name].help})" if known[name].help else ""))
        clean[name] = v
    with _lock:
        d = _load()
        cur = {k: v for k, v in d.get(lab.id, {}).items() if k in known and k not in values}
        cur.update(clean)
        if cur:
            d[lab.id] = cur
        else:
            d.pop(lab.id, None)
        f = _file()
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_suffix(".tmp")
        tmp.write_text(json.dumps(d, indent=1, sort_keys=True), encoding="utf-8")
        tmp.replace(f)
    return cur


def _sub(obj, vals: dict[str, str], regex: bool = False):
    if isinstance(obj, str):
        if "{{" not in obj:
            return obj
        return TOKEN.sub(lambda m: (re.escape(vals[m.group(1)]) if regex else vals[m.group(1)])
                         if m.group(1) in vals else m.group(0), obj)
    if isinstance(obj, list):
        return [_sub(x, vals, regex) for x in obj]
    if isinstance(obj, dict):
        return {k: (obj[k] if k == "inputs" else _sub(obj[k], vals, regex or k in _REGEX_KEYS)) for k in obj}
    return obj


def apply(lab: Lab, values: dict[str, str] | None = None) -> Lab:
    """The lab with every `{{NAME}}` replaced. values=None: the saved values (defaults where none is saved);
    pass {} for the defaults only (offline validation)."""
    if not lab.inputs:
        return lab
    vals = effective(lab, values)
    return Lab.model_validate(_sub(lab.model_dump(), vals))
