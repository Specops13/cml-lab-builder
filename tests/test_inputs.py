"""3.5.0: lab inputs - values from the student's own network ({{NAME}}), e.g. the ISE IP of the ISE series (labs
36-39): schema rules, substitution (regex-escaped in match/absent), saving, the catalog/build hooks, the web API
and the CLI."""
import io
import zipfile
from pathlib import Path

import pytest
from pydantic import ValidationError
from typer.testing import CliRunner

from cmllab import catalog, inputs, packs, service
from cmllab.cli import app as cli_app
from cmllab.schema import Lab
from test_web_labs import make, upload

ROOT = Path(__file__).resolve().parents[1]
ISE = ROOT / "examples" / "36-ise-radius-bringup"


def _zip(d: Path) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for f in d.iterdir():
            if f.is_file():
                z.write(f, f.name)
    return buf.getvalue()


def _ise_lab() -> Lab:
    return packs.pack_lab(packs.read_dir(ISE))


def test_schema_rules():
    lab = _ise_lab()
    data = lab.model_dump()
    bad = {**data, "inputs": []}                           # token without a declaration
    with pytest.raises(ValidationError, match=r"\{\{ISE_IP\}\} is used but not declared"):
        Lab.model_validate(bad)
    dup = {**data, "inputs": data["inputs"] * 2}
    with pytest.raises(ValidationError, match="duplicate input ISE_IP"):
        Lab.model_validate(dup)
    for name in ("ise_ip", "1X", "A-B"):
        with pytest.raises(ValidationError, match="upper case"):
            Lab.model_validate({**data, "inputs": [{**data["inputs"][0], "name": name}]})
    with pytest.raises(ValidationError, match="does not match its pattern"):
        Lab.model_validate({**data, "inputs": [{**data["inputs"][0], "default": "not-an-ip"}]})


def test_apply_defaults_and_values_regex_escaped():
    lab = _ise_lab()
    assert "{{ISE_IP}}" in lab.steps[1].config["SW1"]
    d = inputs.apply(lab, {})
    assert "address ipv4 192.168.1.50 auth-port 1812" in d.steps[1].config["SW1"]
    assert "{{" not in str(d.model_dump(exclude={"inputs"}))
    v = inputs.apply(lab, {"ISE_IP": "10.9.8.7"})
    chk = next(c for st in v.steps for c in st.checks if c.id == "sw1-aaa-server")
    assert r"host 10\.9\.8\.7, auth-port 1812" in chk.match[0]          # escaped in regexes
    ping = next(c for st in v.steps for c in st.checks if c.id == "sw1-ping-ise")
    assert ping.command == "ping 10.9.8.7 repeat 5"                     # plain in commands
    assert "10.9.8.7" in v.task and v.inputs == lab.inputs
    plain = packs.pack_lab(packs.read_dir(ROOT / "examples" / "34-isis-levels-route-leak"))
    assert inputs.apply(plain) is plain                                 # labs without inputs are untouched


def test_save_validate_and_missing():
    lab = _ise_lab()
    assert inputs.missing(lab) == ["ISE IP address"]
    with pytest.raises(inputs.InputError, match="is not valid"):
        inputs.save(lab, {"ISE_IP": "999.1.1.1"})
    with pytest.raises(inputs.InputError, match="has no input"):
        inputs.save(lab, {"OTHER": "x"})
    assert inputs.save(lab, {"ISE_IP": " 10.1.2.3 "}) == {"ISE_IP": "10.1.2.3"}
    assert inputs.saved(lab.id) == {"ISE_IP": "10.1.2.3"} and inputs.missing(lab) == []
    assert inputs.effective(lab) == {"ISE_IP": "10.1.2.3"}
    assert inputs.describe(lab)[0]["value"] == "10.1.2.3"
    assert inputs.save(lab, {"ISE_IP": ""}) == {}                       # an empty value clears it
    assert inputs.missing(lab) == ["ISE IP address"]


def test_installed_lab_uses_saved_value_and_build_needs_it(settings):
    rep = packs.install(packs.read_dir(ISE))
    assert rep.ok, rep.errors
    lab = catalog.get("36-ise-radius-bringup")
    assert "address ipv4 192.168.1.50 " in lab.steps[1].config["SW1"]  # default until saved
    with pytest.raises(ValueError, match="set ISE IP address under Lab settings"):
        service.do_build(settings, "36-ise-radius-bringup", lambda m: None)
    inputs.save(catalog.entry("36-ise-radius-bringup").lab, {"ISE_IP": "172.16.5.9"})
    lab = catalog.get("36-ise-radius-bringup")
    assert "address ipv4 172.16.5.9 auth-port 1812" in lab.steps[1].config["SW1"]
    assert "172.16.5.9" in lab.task
    # the editor still gets the lab as written
    assert "{{ISE_IP}}" in (catalog.entry(lab.id).path / "lab.yaml").read_text(encoding="utf-8")


def test_web_api_and_cli():
    c, _ = make()
    r = upload(c, "ise.cmllab", _zip(ISE))
    assert r.status_code == 200, r.text
    j = c.get("/api/labs/36-ise-radius-bringup").json()
    assert j["inputs"][0]["name"] == "ISE_IP" and j["inputs"][0]["value"] == ""
    assert j["inputs_missing"] == ["ISE IP address"]
    r = c.post("/api/labs/36-ise-radius-bringup/inputs", json={"values": {"ISE_IP": "nope"}})
    assert r.status_code == 400 and "not valid" in r.text
    assert c.post("/api/labs/36-ise-radius-bringup/inputs", json={"nothing": 1}).status_code == 400
    r = c.post("/api/labs/36-ise-radius-bringup/inputs", json={"values": {"ISE_IP": "10.20.30.40"}})
    assert r.status_code == 200 and r.json()["inputs_missing"] == []
    j = c.get("/api/labs/36-ise-radius-bringup").json()
    assert "10.20.30.40" in j["steps"][1]["config"]["SW1"] and "{{" not in str(j["steps"])
    out = CliRunner().invoke(cli_app, ["inputs", "36-ise-radius-bringup"])
    assert out.exit_code == 0 and "ISE_IP (ISE IP address): 10.20.30.40" in out.output
    out = CliRunner().invoke(cli_app, ["inputs", "36-ise-radius-bringup", "ISE_IP=1.2.3.4"])
    assert out.exit_code == 0 and "1.2.3.4" in out.output
    out = CliRunner().invoke(cli_app, ["inputs", "36-ise-radius-bringup", "ISE_IP"])
    assert out.exit_code == 2
