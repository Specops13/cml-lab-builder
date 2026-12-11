"""3.4.0: Catalyst SD-WAN nodes (Manager/Validator/Controller on Viptela OS, Catalyst 8000v edges in controller mode)
and the CML external connector: node definitions, day-0 rendering, schema rules, sizing, and console sessions against
a scripted fake of the Viptela OS / IOS XE SD-WAN consoles (commit-based config, forced first-login password change,
a hostname that changes while the session is open)."""
from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from cmllab import console, packs, platforms, sizing
from cmllab.cml import node_os
from cmllab.console import ConsoleError, DeviceSession, config_script, login_creds
from cmllab.platforms import DEFINITIONS, SDWAN_PASSWORD, is_linux, is_verbatim
from cmllab.render import full_config, to_topology
from cmllab.schema import Lab

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "examples" / "35-sdwan-fabric-bringup"


class FakeSdwan:
    """One console: login (Viptela `login:` or IOS XE `Username:`), optional forced password change of admin/admin,
    `config` / `config-transaction` with sub-mode prompts, commit (hostname changes take effect on commit), abort."""

    def __init__(self, host="Validator", edge=False, users=None, must_change=False, reject=()):
        self.host, self.edge, self.must_change, self.reject = host, edge, must_change, reject
        self.users = dict(users or {"admin": SDWAN_PASSWORD})
        self.out, self.inbuf, self.mode, self.user, self.closed = "", "", "login", None, False
        self.sent, self.cfg_depth, self.pending_host, self.committed = [], 0, None, []
        self.staged = []

    def recv_ready(self):
        return bool(self.out)

    def recv(self, n):
        d, self.out = self.out[:n], self.out[n:]
        return d.encode()

    def prompt(self):
        sub = "" if self.mode != "config" else ("(config)" if self.cfg_depth == 0 else "(config-x)")
        return f"\r\n{self.host}{sub}# "

    def send(self, data):
        self.inbuf += data
        while "\r" in self.inbuf:
            line, self.inbuf = self.inbuf.split("\r", 1)
            self.sent.append(line)
            self.handle(line)

    def handle(self, line):
        if self.mode == "login":
            if not line:
                self.out += "\r\n" + ("Username: " if self.edge else f"{self.host} login: ")
                return
            self.user, self.mode = line, "password"
            self.out += line + "\r\nPassword: "
        elif self.mode == "password":
            if self.users.get(self.user) != line:
                self.mode = "login"
                self.out += "\r\n% Login invalid\r\n\r\n" + ("Username: " if self.edge else f"{self.host} login: ")
            elif self.must_change and line == "admin":
                self.mode = "newpw"
                self.out += "\r\nDefault admin password needs to be changed.\r\n\r\n\r\nEnter new password: "
            else:
                self.mode = "exec"
                self.out += self.prompt()
        elif self.mode == "newpw":
            self.newpw, self.mode = line, "confirmpw"
            self.out += "\r\nConfirm password: "
        elif self.mode == "confirmpw":
            assert line == self.newpw
            self.users["admin"], self.mode, self.must_change = line, "exec", False
            self.out += self.prompt()
        elif self.mode == "exec":
            if line in ("config", "config-transaction"):
                self.mode, self.cfg_depth = "config", 0
                self.out += line + "\r\n" + ("Entering configuration mode terminal" if not self.edge else
                                             "admin connected from 127.0.0.1 using console on " + self.host) + self.prompt()
            else:
                self.out += line + "\r\n" + self.prompt()
        elif self.mode == "config":
            stripped = line.strip()
            if stripped == "commit":
                if any(r in self.staged for r in self.reject):
                    self.out += line + "\r\nAborted: 'system site-id': value is out of range" + self.prompt()
                    return
                self.committed += self.staged
                self.staged = []
                if self.pending_host:
                    self.host, self.pending_host = self.pending_host, None
                self.out += line + "\r\nCommit complete." + self.prompt()
            elif stripped in ("end", "abort"):
                if stripped == "abort":
                    self.staged, self.pending_host = [], None
                self.mode = "exec"
                self.out += line + "\r\n" + self.prompt()
            elif stripped == "exit":
                self.cfg_depth = max(0, self.cfg_depth - 1)
                self.out += line + self.prompt()
            else:
                self.staged.append(stripped)
                if stripped.startswith(("hostname ", "host-name ")):
                    self.pending_host = stripped.split()[1]
                if stripped.startswith(("system", "vpn ", "interface ", "sdwan", "tunnel-interface", "omp",
                                        "address-family")):
                    self.cfg_depth += 1
                self.out += line + self.prompt()


def session(fake, os_="sdwan"):
    chan = console._Chan(fake, timeout=5)
    s = DeviceSession(chan, "", "cisco", "cisco", os=os_, creds=login_creds(type("S", (), {
        "device_username": "cisco", "device_password": "cisco"})(), os_), name=fake.host)
    s.login(attempts=3, ready_timeout=20)
    return s


def test_sdwan_definitions_render_and_sizing():
    assert {d for d in DEFINITIONS if d.startswith("cat-sdwan")} == {
        "cat-sdwan-manager", "cat-sdwan-validator", "cat-sdwan-controller", "cat-sdwan-edge"}
    v, ec = DEFINITIONS["cat-sdwan-validator"], DEFINITIONS["external_connector"]
    assert v.ifname(0) == "ge0/0" and v.mgmt == "eth0" and v.first_slot == 1
    assert ec.ifname(0) == "port" and ec.ports == 1
    with pytest.raises(ValueError):
        ec.ifname(1)
    assert is_linux("external_connector") and not is_linux("cat-sdwan-manager") and is_verbatim("cat-sdwan-edge")
    lab = packs.pack_lab(packs.read_dir(LAB))
    topo = to_topology(lab, platforms.get("iol"), "CML-")
    nodes = {n["label"]: n for n in topo["nodes"]}
    assert nodes["LAN"]["configuration"] == "System Bridge" and nodes["LAN"]["node_definition"] == "external_connector"
    assert [(i["id"], i["label"], i["slot"]) for i in nodes["LAN"]["interfaces"]] == [("i0", "port", 0)]
    assert [(i["label"], i["slot"]) for i in nodes["Validator"]["interfaces"]][:2] == [("eth0", 0), ("ge0/0", 1)]
    assert nodes["Edge1"]["configuration"] == "" and nodes["Manager"]["configuration"].startswith("#cloud-config\n")
    assert "hostname" not in nodes["Validator"]["configuration"]                 # verbatim: no IOS base lines
    assert full_config(lab, "Validator", platforms.get("iol"), {"Validator": "system\n site-id 1\n"}) == \
        nodes["Validator"]["configuration"]                                       # never appended to cloud-init
    assert node_os(lab) == {"Manager": "sdwan", "Validator": "sdwan", "Controller": "sdwan", "SW-DC": "ios",
                            "INET": "ios", "Edge1": "sdwan-edge", "Edge2": "sdwan-edge", "LAN": "none"}
    est = sizing.estimate(lab)
    assert est["estimate_gb"] == 50.0 and est["vcpus"] == 24 and est["heavy"]


def test_schema_rules_for_connectors_and_sdwan_nodes():
    d = yaml.safe_load((LAB / "lab.yaml").read_text(encoding="utf-8"))
    bad = yaml.safe_load(yaml.safe_dump(d))
    bad["nodes"][-1]["config"] = "System Bridge\nNAT"                              # LAN: one line only
    bad["nodes"][1]["config"] = "system\n host-name Validator\n"                  # Viptela day-0 is cloud-init
    bad["links"][0]["a"]["port"] = 1                                               # a connector has one port
    bad["steps"][0]["checks"].append({"id": "x", "description": "x", "device": "LAN", "command": "show x",
                                      "match": ["x"]})
    with pytest.raises(ValidationError) as ei:
        Lab.model_validate(bad)
    msg = str(ei.value)
    assert "LAN: an external_connector's config is one line" in msg
    assert "Validator: a cat-sdwan-validator node's config is cloud-init" in msg
    assert "external_connector node has 1 port(s); port 1 does not exist" in msg
    assert "LAN: Linux hosts are not configured or graded by the app (nor are external connectors)" in msg
    Lab.model_validate(d)


def test_config_script_steps_out_instead_of_end_on_commit_based_clis():
    text = "system\n host-name V\nvpn 0\n interface ge0/0\n  ip address 1.1.1.1/24\n  no shutdown\n"
    assert config_script(text, "sdwan") == ["system", "host-name V", "exit", "vpn 0", "interface ge0/0",
                                            "ip address 1.1.1.1/24", "no shutdown"]
    assert "end" not in config_script(text, "sdwan-edge") and "end" in config_script(text, "ios")


def test_viptela_login_paging_and_commit():
    fake = FakeSdwan("Validator")
    s = session(fake)
    assert s.hostname == "Validator" and "paginate false" in fake.sent and "terminal length 0" not in fake.sent
    log = s.configure("system\n host-name Validator\n system-ip 10.255.0.2\nvpn 0\n interface ge0/0\n  no shutdown\n",
                      "sdwan")
    assert fake.sent[fake.sent.index("system") - 1] == "config" and "commit" in fake.sent and fake.sent[-1] == "end"
    assert "system-ip 10.255.0.2" in fake.committed and "Commit complete" in log
    assert s.run("show running-config system").strip() == ""


def test_failed_commit_aborts_the_transaction_and_names_the_error():
    fake = FakeSdwan("Validator", reject=("site-id 99999",))
    s = session(fake)
    with pytest.raises(ConsoleError, match="commit failed: Aborted"):
        s.configure("system\n site-id 99999\n", "sdwan")
    assert fake.sent[-1] == "abort" and fake.mode == "exec" and not fake.committed


def test_edge_first_login_sets_the_lab_password_and_follows_the_new_hostname():
    fake = FakeSdwan("Router", edge=True, users={"admin": "admin"}, must_change=True)
    s = session(fake, "sdwan-edge")
    assert fake.users["admin"] == SDWAN_PASSWORD and any("(new_pw)" in t for t in s.trace)
    assert "terminal length 0" in fake.sent
    s.configure("hostname Edge1\nsystem\n system-ip 10.255.0.11\n", "sdwan-edge")
    assert fake.sent[fake.sent.index("hostname Edge1") - 1] == "config-transaction" and fake.host == "Edge1"
    s.run("show sdwan control connections")                      # the prompt is now Edge1#, not Router#
    assert fake.sent[-1] == "show sdwan control connections"
    assert login_creds(type("S", (), {"device_username": "u", "device_password": "p"})(), "sdwan-edge")[:2] == [
        ("admin", SDWAN_PASSWORD), ("admin", "admin")]
