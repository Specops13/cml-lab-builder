"""Lab definition schema (one lab.yaml per lab) + semantic validation."""
from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from .templates import expand_check

from .platforms import DEFINITIONS, MAX_PORTS, PLATFORMS, is_linux, node_def, placeholders

_NAME = re.compile(r"^[A-Za-z][A-Za-z0-9_-]{0,30}$")


def version_key(v) -> tuple:
    """Comparable form of a lab version ('2' > '1.10' > '1.9' > '1'); unparsable parts count as 0."""
    import re as _re
    parts = [int(x) if x.isdigit() else 0 for x in _re.split(r"[.\-]", str(v or "1").strip().lstrip("vV"))]
    while len(parts) > 1 and parts[-1] == 0:     # '1.0' == '1'
        parts.pop()
    return tuple(parts) or (1,)


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Node(_Strict):
    """A router or switch. `config` is the starting config (hostname is added automatically)."""
    name: str = Field(description="Node label/hostname: letter first, then letters/digits/_/-, max 31 chars (e.g. R1, SW1)")
    kind: Literal["router", "switch"] = Field(description="router -> iol-xe / iosv; switch -> ioll2-xe / iosvl2")
    x: int = Field(default=0, description="Canvas X position in CML")
    y: int = Field(default=0, description="Canvas Y position in CML")
    config: str = Field(description="Starting IOS config (no hostname line needed). Use %if0%..%if3% for data interfaces")
    definition: str | None = Field(default=None, description=(
        "Optional explicit CML node definition instead of the platform profile's router/switch, e.g. 'nxosv9000' "
        "(NX-OS 9000v, ports 0-3 = Ethernet1/1-1/4), 'cat8000v' (3.3.6+, GigabitEthernet1-4) or 'ubuntu' (3.3.6+, "
        "ens2-ens5, config = cloud-init #cloud-config user-data; a host that is never graded). Write literal "
        "interface names in its config, not %ifN%"))

    @field_validator("name")
    @classmethod
    def _name(cls, v):
        if not _NAME.match(v):
            raise ValueError(f"invalid node name {v!r}")
        return v

    @field_validator("definition")
    @classmethod
    def _definition(cls, v):
        if v is not None and v not in DEFINITIONS:
            raise ValueError(f"unknown node definition {v!r}; supported: {', '.join(sorted(DEFINITIONS))}")
        return v


class Endpoint(_Strict):
    node: str = Field(description="Node name")
    port: int = Field(ge=0, lt=MAX_PORTS, description="Data port index 0-3 (= %if0%..%if3%)")


class Link(_Strict):
    a: Endpoint
    b: Endpoint


class Check(_Strict):
    """A grading check. Either give command/match/absent/min_success directly, or a
    `template` + `params` (see LAB-AUTHORING.md)."""
    id: str
    description: str = ""
    device: str
    mode: Literal["live", "config"] = Field(default="live", description="live = show/ping over the device console; config = regex on the running config fetched via the CML API")
    command: str = Field(default="", description="live only: read-only 'show ...' or 'ping ...' command")
    match: list[str] = Field(default=[], description="Python regexes (multiline: ^ and $ match per line) that must ALL match")
    absent: list[str] = Field(default=[], description="Python regexes that must NOT match")
    min_success: int | None = Field(default=None, ge=1, le=100, description="live ping checks: minimum 'Success rate is N percent'")
    points: int = Field(default=1, ge=1)
    hint: str = Field(default="", description="Shown to the student when the check fails")
    template: str | None = Field(default=None, description="Optional check template (see LAB-AUTHORING.md)")
    params: dict | None = Field(default=None, description="Parameters for the template")

    @model_validator(mode="before")
    @classmethod
    def _expand_template(cls, data):
        return expand_check(data)

    @model_validator(mode="after")
    def _shape(self):
        if not self.description.strip():
            raise ValueError(f"check {self.id}: description is required")
        if self.min_success is None and not (self.match or self.absent):
            raise ValueError(f"check {self.id}: needs match/absent or min_success")
        if self.mode == "config":
            if self.command or self.min_success is not None:
                raise ValueError(f"check {self.id}: config checks take no command/min_success (they match the running config)")
        else:
            if self.min_success is not None and not self.command.strip().startswith("ping"):
                raise ValueError(f"check {self.id}: min_success requires a ping command")
            if not self.command.strip().startswith(("show ", "ping ")):
                raise ValueError(f"check {self.id}: only read-only 'show'/'ping' commands allowed")
        for p in self.match + self.absent:
            try:
                re.compile(p, re.M)
            except re.error as e:
                raise ValueError(f"check {self.id}: bad regex {p!r}: {e}")
        return self


class Fault(_Strict):
    """A predefined fault for "Break my lab": applied on top of a working (solved) lab so the student
    gets a realistic trouble ticket. `config` is IOS config applied after the solution (use `no ...`
    to remove lines). Optional `checks` are graded in addition to the lab checks while the fault is active."""
    id: str = Field(description="Short unique id, e.g. 'r2-wrong-key'")
    title: str = Field(description="Short name of the fault (shown after it is fixed)")
    ticket: str = Field(description="Symptom-only trouble ticket shown to the student (never the cause)")
    device: str = Field(description="Device the fault is applied to")
    config: str = Field(description="IOS config applied after the solution, e.g. 'interface %if0%\\n shutdown'")
    explanation: str = Field(description="Markdown: root cause and the exact fix, shown after the fault is fixed or revealed")
    hints: list[str] = Field(default=[], description="Progressive hints for this fault, vaguest first")
    checks: list[Check] = Field(default=[], description="Extra checks graded while this fault is active")

    @field_validator("id")
    @classmethod
    def _fid(cls, v):
        if not re.match(r"^[a-z0-9][a-z0-9-]{1,40}$", v):
            raise ValueError("fault id must be lowercase letters, digits, dashes")
        return v


class Verify(_Strict):
    """A verification command shown in a walkthrough step, with what good output looks like."""
    device: str
    command: str = Field(description="Read-only 'show ...' or 'ping ...' command to run on the device")
    expect: str = Field(description="Markdown: what to look for in good output (a short excerpt is fine)")

    @model_validator(mode="after")
    def _shape(self):
        if not self.command.strip().startswith(("show ", "ping ")):
            raise ValueError(f"verify command {self.command!r}: only read-only 'show'/'ping' commands allowed")
        if not self.expect.strip():
            raise ValueError(f"verify {self.command!r}: expect is required")
        return self


class Input(_Strict):
    """A value the lab needs from the student's own network (3.5.0), e.g. the IP address of an ISE VM outside CML.
    `{{NAME}}` anywhere in the lab's text is replaced with the student's value (Lab settings on the lab page)."""
    name: str = Field(description="Token name, upper case: `{{NAME}}` in the lab text, e.g. ISE_IP")
    label: str = Field(description="Field label on the lab page, e.g. 'ISE IP address'")
    default: str = Field(description="Example value: used for offline validation, and in the lab until the student saves one")
    pattern: str = Field(default="", description="Optional regex the whole value must match, e.g. an IPv4 address")
    help: str = Field(default="", description="One line under the field: where the value comes from")
    required: bool = Field(default=True, description="Building the lab is refused until the student saves a value")

    @field_validator("name")
    @classmethod
    def _name(cls, v):
        if not re.match(r"^[A-Z][A-Z0-9_]{0,31}$", v):
            raise ValueError("input name must be upper case letters, digits and underscores, e.g. ISE_IP")
        return v

    @model_validator(mode="after")
    def _default_ok(self):
        if self.pattern:
            try:
                ok = re.fullmatch(self.pattern, self.default)
            except re.error as e:
                raise ValueError(f"input {self.name}: bad pattern: {e}")
            if not ok:
                raise ValueError(f"input {self.name}: default {self.default!r} does not match its pattern")
        return self


class Step(_Strict):
    """One step of a walkthrough lab: why, the exact config per device, how to verify it, and optional checks."""
    id: str = Field(description="Short unique id, e.g. 'underlay-ospf'")
    title: str
    explain: str = Field(description="Markdown: what this step builds and why (concepts first, concise)")
    config: dict[str, str] = Field(default={}, description="device -> exact config for this step (copy buttons in the UI)")
    verify: list[Verify] = Field(default=[], description="Verification commands with the expected output")
    checks: list[Check] = Field(default=[], description="Checks run by 'Check this step' (live and/or config)")
    optional: bool = Field(default=False, description="Optional step: not needed to complete the walkthrough")
    apply: bool = Field(default=True, description="Offer 'Apply this step for me' (push the config over the console)")
    exams: list[str] = Field(default=[], description="Exam objectives this step covers, e.g. ['ENCOR 3.2.b'] (3.3.5+; "
                             "or exams.yaml `steps:`)")

    @field_validator("id")
    @classmethod
    def _sid(cls, v):
        if not re.match(r"^[a-z0-9][a-z0-9-]{1,40}$", v):
            raise ValueError("step id must be lowercase letters, digits, dashes")
        return v


class Lab(_Strict):
    """One practice lab (ENCOR is the default track)."""
    id: str = Field(description="Lowercase id: letters, digits, dashes (2-41 chars). Also the folder name")
    type: Literal["challenge", "walkthrough"] = Field(default="challenge", description=(
        "challenge (default): a graded task. walkthrough: a guided build in ordered `steps` (not graded; no "
        "faults or exam mode; completion is tracked separately)"))
    title: str
    track: str = Field(default="ENCOR", min_length=1, max_length=40, description=(
        "Study track the lab belongs to, e.g. ENCOR (default), CCNA, ENARSI, Data center. The progress dashboard "
        "groups by track; the ENCOR exam-domain view uses only ENCOR labs. Needs 2.1.0+: leave it out for ENCOR "
        "labs that should also import into older versions"))
    blueprint: list[str] = Field(description=(
        "Topics. ENCOR labs: 350-401 v1.2 blueprint items, e.g. ['3.2.b']. Other tracks: that exam's topic ids or "
        "short topic names, e.g. ['OSPF']"))
    exams: list[str] = Field(default=[], description=("Cisco exam objectives covered, as '<EXAM> <objective>' from cmllab/exams/*.yaml, e.g. ['ENCOR 3.2.b', 'CCNA 3.4']. 3.3.5+ only: for packs that older apps must import, put them in exams.yaml next to lab.yaml instead"))
    domain: str = Field(description="Domain or area, e.g. '3.0 Infrastructure - Layer 3' (ENCOR) or 'Routing'")
    difficulty: int = Field(ge=1, le=5, description="1 (easy) to 5 (hard)")
    platforms: list[Literal["iol", "iosv"]] = Field(default=["iol", "iosv"], description="Image profiles the lab supports")
    summary: str = Field(description="One-line summary for the catalog")
    nodes: list[Node]
    links: list[Link]
    task: str = Field(description="Markdown task text shown to the student")
    checks: list[Check] = Field(default=[], description=(
        "Challenge labs: needs at least one live and one config check. Walkthroughs: leave empty and put the "
        "checks in the steps"))
    steps: list[Step] = Field(default=[], description="Walkthrough labs only: the ordered steps")
    ram_gb: float | None = Field(default=None, gt=0, le=512, description=(
        "Optional: CML server RAM the lab needs in GB. Default: estimated from the node definitions"))
    solution: dict[str, str] | None = Field(default=None, description="Optional reference solution: device -> config lines")
    solution_summary: str = Field(default="", description=(
        "Markdown shown after the lab is solved (or on 'Reveal solution'): the root cause / what was missing, "
        "the exact fix commands per device, and briefly why it works. Required for new labs; if empty the app "
        "generates a fallback from `solution`"))
    hints: list[str] = Field(default=[], description=(
        "Ordered progressive hints (vague first, most specific last), revealed one at a time with the Hint button. "
        "Never paste the full answer into a hint. If empty, the per-check hints are used in check order"))
    faults: list[Fault] = Field(default=[], description=(
        "Optional predefined faults for 'Break my lab' (random troubleshooting practice on the solved lab)"))
    inputs: list[Input] = Field(default=[], description=(
        "Values from the student's own network (3.5.0), e.g. an ISE server IP: `{{NAME}}` in node configs, task, steps, "
        "checks and solution is replaced with the saved value (regex-escaped in match/absent)"))
    author: str = ""
    version: str = Field(default="1", description=(
        "Content version of the lab, e.g. '1', '2' or '1.1' (default '1'). Raise it whenever you change a published "
        "lab, so installed copies show 'Update available' in the library"))

    @property
    def version_key(self) -> tuple:
        return version_key(self.version)

    @model_validator(mode="before")
    @classmethod
    def _drop_schema_key(cls, data):
        if isinstance(data, dict) and "$schema" in data:
            data = {k: v for k, v in data.items() if k != "$schema"}
        return data

    @field_validator("id")
    @classmethod
    def _id(cls, v):
        if not re.match(r"^[a-z0-9][a-z0-9-]{1,40}$", v):
            raise ValueError("lab id must be lowercase letters, digits, dashes")
        return v

    @model_validator(mode="after")
    def _semantics(self):
        errs = []
        names = [n.name for n in self.nodes]
        if len(set(names)) != len(names):
            errs.append("duplicate node names")
        for p in self.platforms:
            if p not in PLATFORMS:
                errs.append(f"unknown platform {p}")
        used: set[tuple[str, int]] = set()
        for ln in self.links:
            for ep in (ln.a, ln.b):
                if ep.node not in names:
                    errs.append(f"link references unknown node {ep.node}")
                if (ep.node, ep.port) in used:
                    errs.append(f"port {ep.node}:{ep.port} used twice")
                used.add((ep.node, ep.port))
            if ln.a.node == ln.b.node:
                errs.append("self-link not allowed")
        ids = [c.id for c in self.checks] + [c.id for st in self.steps for c in st.checks]
        if len(set(ids)) != len(ids):
            errs.append("duplicate check ids")
        for c in self.checks + [c for st in self.steps for c in st.checks]:
            if c.device not in names:
                errs.append(f"check {c.id} references unknown device {c.device}")
        for dev in (self.solution or {}):
            if dev not in names:
                errs.append(f"solution references unknown device {dev}")
        fids = [f.id for f in self.faults]
        if len(set(fids)) != len(fids):
            errs.append("duplicate fault ids")
        for f in self.faults:
            if f.device not in names:
                errs.append(f"fault {f.id} references unknown device {f.device}")
            if not f.config.strip() or not f.ticket.strip() or not f.explanation.strip():
                errs.append(f"fault {f.id}: config, ticket and explanation are required")
            for c in f.checks:
                if c.device not in names:
                    errs.append(f"fault {f.id}: check {c.id} references unknown device {c.device}")
                if c.id in ids:
                    errs.append(f"fault {f.id}: check id {c.id} clashes with a lab check")
            if any(not h.strip() for h in f.hints):
                errs.append(f"fault {f.id}: hints must not contain empty entries")
        if any(not h.strip() for h in self.hints):
            errs.append("hints must not contain empty entries")
        for n in self.nodes:
            for idx in placeholders(n.config):
                if idx >= MAX_PORTS:
                    errs.append(f"{n.name}: placeholder port {idx} out of range")
            if n.definition and placeholders(n.config):
                errs.append(f"{n.name}: write literal {n.definition} interface names, not %ifN% placeholders")
        linux = {n.name for n in self.nodes if is_linux(n.definition)}
        for n in self.nodes:
            nd = node_def(n.definition)
            os_ = nd.os if nd else "ios"
            if os_ in ("linux", "sdwan") and not n.config.lstrip().startswith("#cloud-config"):
                errs.append(f"{n.name}: a {n.definition} node's config is cloud-init user-data starting with #cloud-config")
            if os_ == "none" and (not n.config.strip() or "\n" in n.config.strip()):
                errs.append(f"{n.name}: an external_connector's config is one line naming the CML bridge "
                            "(System Bridge, NAT or a bridge name)")
        for ln in self.links:
            for end in (ln.a, ln.b):
                nd = node_def(self.node(end.node).definition) if end.node in names else None
                if nd and end.port >= nd.ports:
                    errs.append(f"{end.node}: a {nd.id} node has {nd.ports} port(s); port {end.port} does not exist")
        graded = [c.device for c in self.checks] + [c.device for f in self.faults for c in f.checks] + \
            [c.device for st in self.steps for c in st.checks] + [v.device for st in self.steps for v in st.verify] + \
            [d for st in self.steps for d in st.config] + [d for d in (self.solution or {})]
        for dev in sorted(set(graded) & linux):
            errs.append(f"{dev}: Linux hosts are not configured or graded by the app (nor are external connectors); "
                        "check and configure network devices only")
        errs.extend(self._input_errors())
        if self.type == "walkthrough":
            errs.extend(self._walkthrough_errors(names))
        else:
            if self.steps:
                errs.append("steps are only allowed in walkthrough labs (type: walkthrough)")
            if not self.checks_for("live"):
                errs.append("lab has no live checks")
            if not self.checks_for("config"):
                errs.append("lab has no config checks")
        if errs:
            raise ValueError("; ".join(errs))
        return self

    def _input_errors(self) -> list[str]:
        """`{{NAME}}` tokens must name a declared input, and inputs must be unique (3.5.0)."""
        names = [i.name for i in self.inputs]
        errs = [f"duplicate input {n}" for n in sorted({n for n in names if names.count(n) > 1})]
        used = set(re.findall(r"\{\{([A-Za-z0-9_]+)\}\}", str(self.model_dump(exclude={"inputs"}))))
        errs += [f"{{{{{t}}}}} is used but not declared under inputs" for t in sorted(used - set(names))]
        return errs

    def _walkthrough_errors(self, names: list[str]) -> list[str]:
        errs = []
        if len(self.steps) < 2:
            errs.append("a walkthrough needs at least 2 steps")
        if self.checks:
            errs.append("walkthroughs keep their checks in the steps; leave the lab-level checks empty")
        if self.faults:
            errs.append("walkthroughs have no faults (Break my lab is for challenge labs)")
        if self.solution:
            errs.append("walkthroughs take their solution from the step configs; remove `solution`")
        sids = [st.id for st in self.steps]
        if len(set(sids)) != len(sids):
            errs.append("duplicate step ids")
        for st in self.steps:
            for dev in list(st.config) + [v.device for v in st.verify]:
                if dev not in names:
                    errs.append(f"step {st.id} references unknown device {dev}")
            if any(not v.strip() for v in st.config.values()):
                errs.append(f"step {st.id}: empty config for a device")
            for dev, cfg in st.config.items():
                if dev in names and self.node(dev).definition and placeholders(cfg):
                    errs.append(f"step {st.id}: write literal interface names for {dev}, not %ifN%")
        req = [st for st in self.steps if not st.optional]
        if not any(c.mode == "live" for st in req for c in st.checks):
            errs.append("a walkthrough needs at least one live check in a required step")
        return errs

    @property
    def is_walkthrough(self) -> bool:
        return self.type == "walkthrough"

    @property
    def graded_checks(self) -> list[Check]:
        """Lab checks, or for a walkthrough the checks of its required steps (optional steps are checked only by
        their own 'Check this step')."""
        if self.is_walkthrough:
            return [c for st in self.steps if not st.optional for c in st.checks]
        return list(self.checks)

    def step(self, step_id: str) -> Step:
        for st in self.steps:
            if st.id == step_id:
                return st
        raise KeyError(step_id)

    def step_solution(self, include_optional: bool = True) -> dict[str, str]:
        """Walkthrough: device -> all step configs in order (the finished build)."""
        out: dict[str, str] = {}
        for st in self.steps:
            if st.optional and not include_optional:
                continue
            for dev, cfg in st.config.items():
                out[dev] = out.get(dev, "") + cfg.rstrip() + "\n"
        return out

    @property
    def node_count(self) -> int:
        return len(self.nodes)

    def node(self, name: str) -> Node:
        for n in self.nodes:
            if n.name == name:
                return n
        raise KeyError(name)

    def checks_for(self, mode: str) -> list[Check]:
        return [c for c in self.graded_checks if c.mode == mode]

    @property
    def total_points(self) -> int:
        return sum(c.points for c in self.graded_checks)
