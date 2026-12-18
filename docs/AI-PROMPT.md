# AI prompt for generating CML Lab Builder labs

How to use it:

- **Any AI chat (recommended):** copy everything below the line, replace the
  `{{DESCRIBE YOUR LAB HERE ...}}` placeholder with the lab you want, and paste it into the chat.
  The app's *More > Copy prompt for any AI* menu and `python -m cmllab prompt "your request"` do the
  same with the request already filled in.
- **Assistants that can run code:** write the YAML to `lab.yaml` (or a folder with `lab.yaml`,
  `solution.cfg`, `fixture_solved.yaml` and `fixture_blank.yaml`), then run
  `python -m cmllab validate <path>` until it prints `OK` (solution 100%, starting config 0%), and
  `python -m cmllab pack <path> -o <id>.cmllab`. Send the `.cmllab` file (or the `.yaml`).
- **Importing:** drag the file onto the app's Labs page, click *Import lab*, or run
  `python -m cmllab import <file>`.

Generated from the app (`python -m cmllab docs`). Do not edit by hand.

---

You are generating a Cisco CCNP ENCOR (350-401) practice lab for the 'CML Lab Builder' app,
which builds the lab in Cisco Modeling Labs 2.9 and grades it automatically.

## Lab request
{{DESCRIBE YOUR LAB HERE: topic, devices, difficulty, blueprint items}}

## OUTPUT RULES
- Output exactly ONE lab as YAML that follows the JSON Schema and the guide. Put it in a single ```yaml code block
  and write nothing after the block. (When asked for JSON, output the same structure as one JSON object.)
- Include `solution:` with the exact config lines that solve the lab, for every device that needs changes.
- Include `solution_summary:` (Markdown, REQUIRED): root cause / what was missing, the exact fix commands per device
  in code blocks (with %ifN% placeholders), and 1-3 sentences on why it works.
- Include `hints:`, an ordered list of 2-4 progressive hints (vaguest first). Never paste the full solution into a hint.
- Starting configs (`nodes[].config`) contain only what the student is given (addressing, no shutdown). Never the answer.
- Use %if0%..%if3% / %if0s%..%if3s% for data interfaces everywhere. Never write Ethernet0/x or GigabitEthernet0/x.
- Provide BOTH live checks and config checks. For each key objective, use a live check (state: adjacency/route/ping)
  AND a config check (the command that creates it). Prefer the templates.
- Every config check must pass when `solution` is applied to the starting config, and fail on the starting config alone.
  Match running-config lines exactly as IOS prints them (see "Writing regexes").
- Keep to 2-6 nodes; use only kind router/switch; platforms [iol, iosv] unless a feature needs one.
- id: lowercase-with-dashes, unique and descriptive (never the id of a lab in the online library, e.g. 03-ospf-multiarea).
  Leave `version:` out for a new lab (it defaults to "1"); raise it only when revising a published lab.
- Tag the lab with `exams:` (Cisco exam objectives it really practises, e.g. ["ENCOR 3.2.b", "CCNA 3.4"]; walkthrough
  steps can carry their own `exams:`). Use only objective numbers from the exams listed under "Exam objectives".
- Default to a challenge lab (`type` omitted). Only when the request asks for a guided, step-by-step build, write
  `type: walkthrough` with ordered `steps` (explain, config per device, verify with expected output, checks) and no
  lab-level checks, solution or faults (see "Walkthrough labs" in the guide).
- Mind CML server RAM: IOL nodes need about 1 GB each. Only use a `definition:` such as nxosv9000 (about 12 GB each,
  literal Ethernet1/1-1/4 names) when the request needs NX-OS, and say in the task how much RAM the lab needs.
  Set `ram_gb:` only if the estimate from the node types would be wrong. Labs from 16 GB up are tagged RAM heavy.

## Check templates (machine-readable)
```json
[
 {
  "name": "ospf_neighbor",
  "mode": "live",
  "title": "OSPF neighbor FULL",
  "params": [
   {
    "name": "neighbor_id",
    "description": "Neighbor router ID",
    "required": true,
    "default": null
   }
  ]
 },
 {
  "name": "eigrp_neighbor",
  "mode": "live",
  "title": "EIGRP neighbor up",
  "params": [
   {
    "name": "address",
    "description": "Neighbor IP address",
    "required": true,
    "default": null
   },
   {
    "name": "interface",
    "description": "Local interface (%if0% or Ethernet0/0)",
    "required": false,
    "default": null
   }
  ]
 },
 {
  "name": "bgp_established",
  "mode": "live",
  "title": "BGP session Established",
  "params": [
   {
    "name": "neighbor",
    "description": "Neighbor IP",
    "required": true,
    "default": null
   },
   {
    "name": "remote_as",
    "description": "Neighbor AS number",
    "required": true,
    "default": null
   }
  ]
 },
 {
  "name": "route_present",
  "mode": "live",
  "title": "Route present in routing table",
  "params": [
   {
    "name": "prefix",
    "description": "Prefix, e.g. 2.2.2.2/32",
    "required": true,
    "default": null
   },
   {
    "name": "code",
    "description": "Route code: O, O IA, O E2, D, D EX, B, S, C",
    "required": true,
    "default": null
   },
   {
    "name": "via",
    "description": "Next hop",
    "required": false,
    "default": null
   },
   {
    "name": "vrf",
    "description": "VRF name",
    "required": false,
    "default": null
   }
  ]
 },
 {
  "name": "ping",
  "mode": "live",
  "title": "Ping succeeds",
  "params": [
   {
    "name": "target",
    "description": "Destination IP",
    "required": true,
    "default": null
   },
   {
    "name": "source",
    "description": "Source interface or IP",
    "required": false,
    "default": null
   },
   {
    "name": "min_success",
    "description": "Minimum success %",
    "required": false,
    "default": 80
   }
  ]
 },
 {
  "name": "interface_up",
  "mode": "live",
  "title": "Interface up/up",
  "params": [
   {
    "name": "interface",
    "description": "Interface (%if0% or Ethernet0/0, Loopback0, Tunnel0)",
    "required": true,
    "default": null
   }
  ]
 },
 {
  "name": "vlan_exists",
  "mode": "live",
  "title": "VLAN exists and is active",
  "params": [
   {
    "name": "vlan",
    "description": "VLAN ID",
    "required": true,
    "default": null
   },
   {
    "name": "name",
    "description": "VLAN name",
    "required": false,
    "default": null
   }
  ]
 },
 {
  "name": "show_contains",
  "mode": "live",
  "title": "Show command output matches regex",
  "params": [
   {
    "name": "command",
    "description": "show command",
    "required": true,
    "default": null
   },
   {
    "name": "pattern",
    "description": "Python regex (multiline)",
    "required": true,
    "default": null
   }
  ]
 },
 {
  "name": "config_lines",
  "mode": "config",
  "title": "Running config contains lines",
  "params": [
   {
    "name": "lines",
    "description": "One or more exact config lines (newline separated)",
    "required": true,
    "default": null
   }
  ]
 },
 {
  "name": "config_regex",
  "mode": "config",
  "title": "Running config matches regex",
  "params": [
   {
    "name": "pattern",
    "description": "Python regex (multiline)",
    "required": true,
    "default": null
   }
  ]
 },
 {
  "name": "config_router",
  "mode": "config",
  "title": "Routing process configured",
  "params": [
   {
    "name": "protocol",
    "description": "ospf, eigrp or bgp",
    "required": true,
    "default": null
   },
   {
    "name": "process",
    "description": "Process ID / AS number",
    "required": true,
    "default": null
   }
  ]
 }
]
```

## Authoring guide
# CML Lab Builder - Lab Authoring Guide

A lab is one YAML document (`lab.yaml`). You can share it as:
- **a single `.yaml` file** with the reference solution embedded under `solution:` (simplest), or
- **a `.cmllab` pack** (called `.encorlab` before 2.1.0; both import): a zip containing `lab.yaml`, plus optional `solution.cfg`, `fixture_solved.yaml`,
  `fixture_blank.yaml` and `README.md`, all at the zip root.

To import: drag the file onto the catalog page, click **Import lab**, or run `cmllab import <file>`.
To check a lab before sending it: `cmllab validate <file-or-folder>`. To build a pack: `cmllab pack <folder-or-yaml> -o name.cmllab`.
The JSON Schema is `cml-lab.schema.json` (`cmllab schema`). For autocomplete in VS Code (YAML extension), add
`# yaml-language-server: $schema=./cml-lab.schema.json` as the first line.

## Hard rules (the validator enforces them)
1. `id`: lowercase letters, digits and dashes, 2-41 characters (e.g. `ospf-multiarea-stub`). It must not reuse the id of a lab in the online library (e.g. `03-ospf-multiarea`) unless you are publishing a new version of that lab.
2. Nodes: `kind` is `router` or `switch`. Names start with a letter (`R1`, `SW1`, `ABR`). Keep labs small: 2-6 nodes, max 20.
3. **Interfaces**: each node has 4 data ports, numbered 0-3. Never write literal interface names. Use placeholders:
   - `%if0%` .. `%if3%` -> long name (`Ethernet0/0` on IOL, `GigabitEthernet0/0` on IOSv)
   - `%if0s%` .. `%if3s%` -> short name (`Et0/0` / `Gi0/0`) as shown in table outputs (`show ip ospf interface brief`, `show etherchannel summary`, `show interfaces trunk`, `show standby brief`, `show ip eigrp neighbors`)

   Placeholders work in node configs, solutions, task text, check commands and regexes.
   Loopbacks, Tunnels, Vlan SVIs and Port-channels are written literally (`Loopback0`, `Tunnel0`, `Vlan10`, `Port-channel1`).
4. Links connect `{node, port}` pairs. Each port is used at most once, and a node can't link to itself.
5. `checks` must contain **both** live checks (`mode: live`, the default) **and** config checks (`mode: config`).
6. Include a **reference solution** (`solution:` map, device -> config lines to add). The validator applies it to the starting
   configs and requires every config check to pass (100%). On the untouched starting config, the checks must fail (0% when packing).
   Exception: nodes with an explicit `definition:` (e.g. `nxosv9000`) use their literal names, see "Node definitions".
7. Starting configs only contain what the student is given (usually IP addressing and `no shutdown`). Never put the answer there.
   The app adds `hostname`, `no ip domain lookup`, `no logging console` and console line settings automatically.
8. Live commands must be read-only: they start with `show ` or `ping `.
9. Write a **`solution_summary`** (required for new labs; the validator warns when it's missing) and an ordered **`hints`** list.

## Top-level fields
| Field | Required | Notes |
|---|---|---|
| id, title | yes | |
| track | no | study track, default `ENCOR`; e.g. `CCNA`, `ENARSI`. Progress groups labs by track. Needs 2.1.0+, so leave it out for ENCOR labs |
| blueprint | yes | ENCOR labs: 350-401 v1.2 items, e.g. `["3.2.b"]`; other tracks: that exam's topic ids or short names |
| exams | recommended | Cisco exam objectives the lab covers, e.g. `["ENCOR 3.2.b", "CCNA 3.4", "CCIE-EI 1.4.c"]` (see "Exam objectives"). Needs 3.3.5+; library labs use `exams.yaml` instead |
| domain | yes | e.g. `"3.0 Infrastructure - Layer 3"` |
| difficulty | yes | 1-5 |
| platforms | no | default `[iol, iosv]`. Use both unless a feature needs one image |
| summary | yes | one line for the catalog |
| nodes, links | yes | see above |
| task | yes | Markdown. Give the student addressing, goals and verification commands |
| checks | yes | see below |
| solution | recommended | `{R1: "router ospf 1\n network ...\n"}`. Required for `pack` and AI generation |
| solution_summary | yes (new labs) | Markdown shown when the student scores 100% (or clicks *Reveal solution*). See below |
| hints | recommended | Ordered list, vaguest first. The *Hint* button reveals them one at a time ("Hint 2 of 3") |
| faults | optional | Predefined faults for *Break my lab* (see below) |
| type | no | `challenge` (default) or `walkthrough` (a guided build in `steps`, see below) |
| ram_gb | no | CML server RAM the lab needs, in GB. Default: estimated from the node types (see "RAM estimate") |
| author | no | free text |
| version | no | content version, e.g. `"1"`, `"2"` or `"1.1"` (default `"1"`). Raise it whenever you change a lab that is already published: installed copies then show *Update available* in the library |

## Exam objectives (`exams`, 3.3.5+)
Tag every lab (and, in a walkthrough, every step that teaches something) with the Cisco exam objectives it really
practises. A tag is `<EXAM> <objective>`: the exam id and the objective number exactly as in Cisco's published exam
topics. The app ships the blueprints in `cmllab/exams/*.yaml` (source URL, version and date in each file):
`CCNA` (200-301 v1.1), `ENCOR` (350-401 v1.2), `ENARSI` (300-410 v1.1), `DCCOR` (350-601 v1.2),
`CCIE-EI` (Enterprise Infrastructure v1.1) and `CCIE-DC` (Data Center v3.1). Sub-items use dots, e.g. `ENCOR 3.2.b`,
`CCIE-EI 1.4.f.ii`; a tag on a parent (`CCNA 3.4`) covers its sub-items.
- `python -m cmllab exams` lists the exams, `python -m cmllab exams ENCOR` the objectives, `--coverage` which labs
  cover each one, and `--suggest 3.2.b,3.3.c` proposes tags from blueprint items (the builder's *Suggest* button does
  the same). Keep only what the lab makes the student configure or verify, not everything it mentions.
- Unknown exams or objective numbers are errors; a lab with no tags gets a validator warning (and the library build
  refuses it).
- Inline `exams:` (on the lab and on steps) needs 3.3.5 or later. For a lab that older versions must also open (the
  library), put the tags in **`exams.yaml`** next to `lab.yaml` instead; older versions skip that file:
```yaml
lab: [ENCOR 3.2.b, CCNA 3.4, ENARSI 1.10.c]      # lab-level objectives
steps:                                          # walkthroughs: per step id
  underlay-ospf: [ENCOR 3.2.b, DCCOR 1.1.a]
```
- Adding an exam: drop a `<id>.yaml` file in `cmllab/exams/` with `id`, `code`, `name`, `version`, `source` (the
  official exam-topics URL), `published`, `domains` and the numbered `objectives` copied from Cisco's document. Never
  invent objective numbers.

## RAM estimate and the "RAM heavy" tag
The app shows an estimated CML RAM figure on every lab (catalog, lab page, build confirmation, courses, library). It adds
up the default RAM of each node's CML 2.9 node definition: iol-xe / ioll2-xe 1 GB, iosv 0.5 GB, iosvl2 0.75 GB,
csr1000v 3 GB, cat8000v 4 GB, nxosv9000 12 GB, cat9000v 18 GB, iosxrv9000 20 GB. Labs at or above the threshold in
Settings (default 16 GB) get a red **RAM heavy** tag. If your lab needs a different figure (for example you know the
nodes run with less), set `ram_gb:`; the tooltip then says the figure comes from the author.

## Node definitions other than IOL / IOSv (`definition:`)
A node can ask for a specific CML node definition instead of the platform's router/switch image:
`definition: nxosv9000` (Cisco Nexus 9300v, NX-OS 10.5 in CML 2.9, about 12 GB RAM and 2 vCPUs per node, 10-15 minutes to boot).
- Such a node always uses its own interface names: ports 0-3 are `Ethernet1/1`-`Ethernet1/4` (short `Eth1/1`-`Eth1/4`).
  Write them **literally** in that node's config, steps and checks; `%ifN%` placeholders are not allowed on these nodes.
  The management port `mgmt0` is created unconnected.
- The app writes the NX-OS day-0 config for you: hostname, `no password strength-check`, users `admin` and your device
  username (Settings) with your device password, `no ip domain-lookup`, and CML's boot-variable workaround.
- NX-OS running configs indent by 2 spaces; match lines with `'^\s+...'` rather than a fixed number of spaces.
- NX-OS ping output is `5 packets transmitted, 5 packets received, 0.00% packet loss`, so use a `match:` regex such as
  `'\b[3-5] packets received'`; `min_success` only understands IOS output.
- Other nodes in the same lab (IOL/IOSv hosts) keep using `%ifN%` placeholders as usual.
- The build fails early with a clear message when the CML server doesn't have the node definition.

### Catalyst SD-WAN and the external connector (3.4.0)
`definition: cat-sdwan-manager`, `cat-sdwan-validator`, `cat-sdwan-controller` (Viptela OS) and `cat-sdwan-edge`
(Catalyst 8000v in controller mode), from CML's supplemental reference-platform ISO; `definition: external_connector`
(CML's external connector).
- Ports: Manager and Controller `eth0`-`eth3` on slots 0-3; Validator `ge0/0`-`ge0/3` on slots 1-4 (its `eth0`, VPN 512,
  is created unconnected on slot 0); edge `GigabitEthernet1`-`4` (short `Gi1`); external connector one port (`port`).
- Day-0 configs are used **verbatim**: Manager/Validator/Controller take cloud-init user-data (`#cloud-config` with
  `/etc/confd/init/zcloud.xml` holding `<host-name>` and the admin user, see `examples/35-sdwan-fabric-bringup`), an
  edge may be empty (it boots unconfigured in controller mode), an external connector's config is one line naming the
  bridge (`System Bridge`, `NAT`, ...). No hostname lines are added, solution configs are never appended, snapshots
  skip these nodes.
- Logins: `admin` / `C1sco-SDWAN-Lab1` (`platforms.SDWAN_PASSWORD`). Put it in the controllers' day-0 (sha512-crypt in
  zcloud.xml); the app answers an edge's forced first-login password change with it.
- Checks are **live only** (CML cannot extract a Viptela OS config, and extracting an edge's replaces its day-0 file):
  Viptela OS commands (`show control connections`, `show orchestrator connections`, `show running-config system`; no
  `ping`, it does not stop by itself) and IOS XE SD-WAN commands (`show sdwan ...`, `ping vrf ...`).
- Step `config:` is pushed with `config` + `commit` (Viptela OS) or `config-transaction` + `commit` (edges); a rejected
  line or a failed commit aborts the whole transaction. GUI work and `request ...` exec commands go in the explanation.
- External connectors are never configured or graded; don't reference them in steps or checks.
- Sizing: Manager 32 GB / 10 vCPUs, Controller 4 GB / 2, Validator 2 GB / 2, edge 5 GB / 4 (CML defaults).

### Lab settings: values from the student's network (`inputs`, 3.5.0)
A lab that talks to something outside CML (an ISE VM, a syslog server on the LAN) needs its address, which only the
student knows. Declare it under `inputs:` and write `{{NAME}}` wherever the value goes:
```yaml
inputs:
- name: ISE_IP                       # upper case: letters, digits, underscores
  label: ISE IP address              # field label under "Lab settings" on the lab page
  default: 192.168.1.50              # example value: used offline (validate, fixtures) and until the student saves one
  pattern: '(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)'   # optional: full-match regex
  help: The IP address of your ISE VM on the LAN that CML's System Bridge is on.
  required: true                     # default: Build is refused until the student saves a value
```
- `{{ISE_IP}}` is replaced in node configs, task, steps (explain, config, verify, checks), solution, solution summary
  and hints. In check `match` / `absent` regexes the value is inserted regex-escaped, so `host {{ISE_IP}},` is safe.
- Every `{{NAME}}` must be declared (validator error otherwise). Values are saved per lab in the data folder
  (`lab_inputs.json`) from **Lab settings** on the lab page or `cml-lab-builder inputs <lab> NAME=value`.
- Fixtures are recorded with the **default** value: a check command `ping {{ISE_IP}} repeat 5` is keyed
  `ping 192.168.1.50 repeat 5` in `fixture_solved.yaml`.
- Older apps (before 3.5.0) refuse labs with `inputs`. Examples: `examples/36-ise-radius-bringup` .. `39-...`.

## Walkthrough labs (`type: walkthrough`)
A walkthrough is a guided build instead of a challenge: ordered steps, each with an explanation, the exact config per
device, verification commands with what good output looks like, and checks for **Check this step**. Walkthroughs have no
faults, no exam mode and no score: the app records which steps passed and when every required step passed (completed),
separately from your mastery. Rules:
- `type: walkthrough`, at least 2 `steps`, no lab-level `checks`, `solution` or `faults` (the solution is the step
  configs in order, and *Break my lab* / exam mode don't apply).
- At least one live check in a required (non-optional) step. Check ids must be unique across all steps.
- Starting configs are the real starting point (often nothing but the hostname the app adds).
```yaml
steps:
  - id: underlay-ospf                 # lowercase-with-dashes, unique
    title: "Underlay: OSPF between the loopbacks"
    explain: |                        # Markdown: what this step builds and why. Concepts first, short.
      ...
    config:                           # device -> exact config lines for this step (copy buttons in the UI)
      LEAF1: |
        feature ospf
        router ospf UNDERLAY
          router-id 10.0.0.11
    verify:                           # read-only commands the student runs, with the expected result
      - device: LEAF1
        command: show ip ospf neighbors
        expect: "Two neighbors in `FULL/ -`."
    checks:                           # same format as lab checks; live and/or config
      - id: ospf-leaf1-nbrs
        description: LEAF1 is FULL with both spines
        device: LEAF1
        command: show ip ospf neighbors
        match: ['^\s*10\.0\.0\.1\s+\d+\s+FULL']
    optional: false                   # true: an extra step that is not needed to complete the walkthrough
    apply: true                       # offer "Apply this step for me" (types the config over the console)
```
- **Apply this step for me** types the step's config in configuration mode on each device: it sends `exit` whenever the
  indentation steps back out of a sub-mode (on NX-OS also after a mode command with nothing under it, such as a bare
  `address-family l2vpn evpn`), starts every top-level block from global configuration mode, and stops at the first
  line the device rejects. So indent sub-mode lines consistently (NX-OS style: 2 spaces per level).
- Steps are checked with the step's own checks only. **Check every step** checks them all in one pass.
- `solution_summary` is shown on the final summary page next to the complete config per device.
- Offline validation applies every step's config and requires all step checks (optional steps too) to pass; on the
  starting config, checks may pass in early steps (for example a cabling check), but not all of them.

## Solution summary and hints
`solution_summary` is a short Markdown block with three parts:
1. **Root cause** (troubleshooting labs) or **what was missing** (config labs): one or two sentences.
2. **Fix**: the exact commands, per device, in fenced code blocks. Use the `%ifN%` placeholders.
3. **Why it works**: one to three sentences.

````yaml
solution_summary: |
  **What was missing:** EIGRP was not enabled on either router.

  **Fix**
  R1:
  ```
  router eigrp 100
   network 1.1.1.1 0.0.0.0
   network 10.0.12.0 0.0.0.255
  ```

  **Why it works:** the `network` statements enable EIGRP on the matching interfaces.
  Both routers use AS 100, so they form a neighborship and exchange their loopbacks.
hints:
  - Which routing protocol and AS number does the task ask for?
  - Both routers need the protocol enabled on the link and on their loopback.
  - "Use `network 10.0.12.0 0.0.0.255` and `network <loopback> 0.0.0.0` under `router eigrp 100`."
````

If `solution_summary` is empty, the app generates a fallback that lists the solution lines per device.
If `hints` is empty, the Hint button uses the per-check `hint` texts in check order.
Hints go from vague to specific. The last one may name the feature, but should not paste the whole solution.

## Faults ("Break my lab")

Optional. Each fault breaks the **solved** lab in one realistic way. *Break my lab* rebuilds the lab with
starting config + solution + one random fault config, and the student gets only the `ticket` (symptoms).

```yaml
faults:
  - id: r2-wrong-key            # lowercase, unique
    title: Wrong EIGRP key-string on R2
    device: R2
    ticket: R2 has had no EIGRP neighbors since a password change.   # symptoms only, never the cause
    config: |                   # IOS lines applied after the solution; use "no ..." to remove lines
      key chain EIGRP-KEYS
       key 1
        key-string WRONG
    explanation: |              # Markdown: root cause, exact fix, why
      **Root cause:** ... **Fix (R2):** ...
    hints: ["vaguest hint", "more specific hint"]
    checks:                     # optional extra checks graded while this fault is active
      - id: f-r2-cfg-key
        mode: config
        device: R2
        description: R2 uses the shared key string
        match: ['^key chain EIGRP-KEYS\s*\n\s+key 1\s*\n\s+key-string ENCOR\s*$']
```

The validator applies every fault offline (IOS-style merge: a line replaces the same setting, `no X` removes it) and
requires that at least one config-mode check (lab checks + the fault's `checks`) **fails** with the fault and that
all of them still pass without it. Avoid faults whose fix is not visible in the running config as you wrote it
(for example NTP keys, which IOS stores encrypted).

## Checks
Each check has `id`, `device`, `description` (optional when using a template), `points` (default 1) and `hint` (shown next to a failed check).
Direct form:
```yaml
- id: r1-ospf-nbr
  mode: live                      # default
  description: R1 has a FULL adjacency with 2.2.2.2
  device: R1
  command: show ip ospf neighbor
  match: ['^2\.2\.2\.2\s+\d+\s+FULL/']   # Python regex, multiline (^/$ per line); ALL must match
  absent: []                      # regexes that must NOT match
  hint: Check areas and network types.
- id: r1-ping
  device: R1
  command: ping 2.2.2.2 source Loopback0 repeat 5
  min_success: 80                 # ping checks: parse "Success rate is N percent"
  description: R1 reaches 2.2.2.2
- id: r1-cfg-area
  mode: config                    # regex on the running config (no command)
  description: Area 1 is totally stubby on the ABR
  device: R1
  match: ['^ area 1 stub no-summary\s*$']
```

### Templates (preferred: their regexes are tested against real IOS output)
Write `template:` and `params:` instead of command/match. The description is generated if you leave it out.

| template | mode | params | expands to |
|---|---|---|---|
| ospf_neighbor | live | neighbor_id | `show ip ospf neighbor` contains `<id> ... FULL/` |
| eigrp_neighbor | live | address, interface? | `show ip eigrp neighbors` row for the address (and interface) |
| bgp_established | live | neighbor, remote_as | `show ip bgp summary` row ending in a prefix count (= Established) |
| route_present | live | prefix (a.b.c.d/len), code (O, O IA, O E2, D, D EX, B, S, C), via?, vrf? | `show ip route [vrf X]` line `<code> <prefix>`. The mask is optional because IOS hides it when a major network has one mask |
| ping | live | target, source?, min_success (default 80) | `ping <target> [source X] repeat 5` |
| interface_up | live | interface | `show interfaces X` contains `X is up, line protocol is up` |
| vlan_exists | live | vlan, name? | `show vlan brief` row `<vlan> <name> active` |
| show_contains | live | command, pattern | any show command + regex |
| config_router | config | protocol (ospf/eigrp/bgp), process | `router ospf 1` / `router eigrp 100` (or named-mode AS 100) / `router bgp 65000` |
| config_lines | config | lines (newline separated) | each exact line must exist (leading spaces ignored) |
| config_regex | config | pattern | regex on the running config |

## Writing regexes that match real IOS output
- **Route tables**: when a classful network has a single mask, IOS prints `      2.0.0.0/32 is subnetted, 1 subnets` and then
  `D        2.2.2.2 [90/409600] via ...` **without** the mask. Use `route_present` or make the mask optional: `2\.2\.2\.2(/32)?\s`.
- **Codes**: `O`, `O IA`, `O E1`, `O E2`, `O N1`, `O N2`, `D`, `D EX`, `B`, `S`, `S*`, `C`, `L`. A default route learned in a
  (totally) stubby area shows as `O*IA  0.0.0.0/0`. Match with `'^O\*IA\s+0\.0\.0\.0/0'`.
- **OSPF neighbor** rows: `2.2.2.2           0   FULL/  -        00:00:35    10.0.12.2       Ethernet0/0`
  (point-to-point = `FULL/  -`; broadcast = `FULL/DR`, `FULL/BDR`, `FULL/DROTHER`).
- **Running config** (config mode): sub-commands are indented by one space (`router ospf 1` then ` network ...`).
  Under named EIGRP and BGP address families the indent is deeper, so prefer `^\s+...`.
  IOS normalizes what you type:
  - `network 10.0.12.0` without a wildcard becomes classful `network 10.0.0.0` under EIGRP
  - BGP `network` / `neighbor ... next-hop-self` lines appear under ` address-family ipv4`
  - secrets are encrypted (`key-string 7 ...`, `ntp authentication-key 1 md5 <hash> 7`), so don't match clear-text keys
  - SNMPv3 users never appear in the running config
  - VLANs appear in the running config only in VTP transparent/off mode, so check VLANs with live `show vlan brief`
- To check a line inside one interface block, use:
  `'^interface %if0%\s*\n(?:[ \t].*\n)*?[ \t]+ip ospf network point-to-point'`
- Escape dots in IP addresses (`10\.0\.12\.1`). In YAML, put regexes in single quotes.

## Offline testing
`cmllab validate <file>` checks the schema, interface names, node limit and both platforms. It then applies the solution and
grades the **config** checks (solution must be 100%, starting config 0%). Live checks are only fully tested when the pack
contains `fixture_solved.yaml` / `fixture_blank.yaml` (recorded command output: `{DEVICE: {"show ...": "output"}}`).
Otherwise only their syntax is checked, so prefer templates for live checks.
In the app, **Test lab -> Live test** builds a throw-away copy in CML with the solution applied and grades it for real.

## Pack file formats
`solution.cfg` (instead of an embedded `solution:`): one block per device, each starting with `! device NAME`:
```
! device R1
router ospf 1
 network 10.0.12.0 0.0.0.255 area 0
! device R2
router ospf 1
 network 10.0.12.0 0.0.0.255 area 0
```
`fixture_solved.yaml` / `fixture_blank.yaml`: recorded output of every live check's command, keyed by device and the
**exact expanded command** (templates expand to e.g. `show ip ospf neighbor`, `show ip route`,
`ping 1.1.1.1 source Loopback0 repeat 5`). Placeholders such as `%if0%` work in the output. Missing pings count as failed,
and other missing commands return empty output. `show running-config` is simulated from starting config + solution, so don't record it.
```yaml
R1:
  show ip ospf neighbor: |
    Neighbor ID     Pri   State           Dead Time   Address         Interface
    2.2.2.2           1   FULL/BDR        00:00:35    10.0.12.2       %if0%
```
With both fixtures present, `validate` must show `live solution=100% blank=0%` as well as config.

## Courses (`.cmlcourse`, formerly `.encorcourse`)
A course is a zip that bundles labs into a study track:
```
course.yaml              # required
labs/<lab-id>/lab.yaml   # optional bundled labs, one folder per lab (+ solution.cfg, fixtures, README.md)
```
```yaml
id: ospf-mastery                 # lowercase letters, digits and dashes
title: "OSPF Mastery: design, areas and troubleshooting"
description: Three labs in study order ...
author: Your Name                # optional
version: "1.0"                   # optional
labs: [03-ospf-multiarea, ospf-multiarea-stub, troubleshoot-ospf-7node]   # study order (max 50)
```
Every listed lab must be bundled in the course file, already installed, or published in the lab library: installing a
course from the library (or importing a course file while online) installs the listed labs it doesn't bundle from the
library first (*Install all*). Each bundle folder must be named after its lab id, and every bundled lab must pass the
normal validation, otherwise nothing is installed. Build and validate one with
`python -m cmllab course build <folder> [--labs-from examples/] -o my.cmlcourse`.

## Publishing in the lab library
Since 2.0.0 the app ships without labs; every lab, including the former built-in labs, is a pack in the online library
(`library/` in the project repo, with `.cmllab` / `.cmlcourse` files; `labs/` keeps the same packs as `.encorlab` /
`.encorcourse` for 2.0 and older). Lab sources live in `labsrc/<id>/` (and `examples/<id>/`), courses in `examples/courses/`.
`python packaging/build_library.py` packs them reproducibly, validates every lab strictly (solution 100%, starting config
0%) and writes `library/index.json` (and `labs/index.json`) with each file's sha256, size, version, RAM estimate and the recommended starter set
(`labsrc/library.yaml`). It refuses a changed pack whose `version:` was not raised, and a lab without exam-objective
tags (`exams.yaml`) or with an unknown objective. Anyone can host a library: serve a
folder with `index.json` and the packs over https and set *Settings > Library URL* (http is accepted only for
localhost).

## Full example
See the example below (also shipped as `example-lab.yaml`).


## Example lab (valid; copy its structure)
```yaml
# yaml-language-server: $schema=./cml-lab.schema.json
id: example-eigrp-pair
title: "Example: EIGRP between two routers"
blueprint: ["3.2.a"]
exams: ["ENCOR 3.2.a", "ENARSI 1.9", "CCIE-EI 1.3.a"]   # Cisco exam objectives covered (3.3.5+; see "Exam objectives")
domain: "3.0 Infrastructure - Layer 3"
difficulty: 1
platforms: [iol, iosv]
summary: Two routers, one link. Enable EIGRP AS 100 and exchange loopbacks.
author: CML Lab Builder
version: "1"
nodes:
  - name: R1
    kind: router
    x: -150
    y: 0
    config: |
      interface Loopback0
       ip address 1.1.1.1 255.255.255.255
      interface %if0%
       description to R2
       ip address 10.0.12.1 255.255.255.0
       no shutdown
  - name: R2
    kind: router
    x: 150
    y: 0
    config: |
      interface Loopback0
       ip address 2.2.2.2 255.255.255.255
      interface %if0%
       description to R1
       ip address 10.0.12.2 255.255.255.0
       no shutdown
links:
  - {a: {node: R1, port: 0}, b: {node: R2, port: 0}}
task: |
  # EIGRP between two routers

  R1 %if0% (10.0.12.1/24) connects to R2 %if0% (10.0.12.2/24).
  Loopback0: R1 1.1.1.1/32, R2 2.2.2.2/32.

  1. Enable EIGRP AS 100 on both routers.
  2. Advertise the link and each Loopback0.
  3. R1 must ping 2.2.2.2 sourced from Loopback0.
checks:
  # live checks: run over the device console
  - id: r1-nbr
    template: eigrp_neighbor
    device: R1
    params: {address: 10.0.12.2, interface: "%if0%"}
    hint: Same AS on both routers and a network statement for 10.0.12.0/24.
  - id: r1-route
    template: route_present
    device: R1
    params: {prefix: 2.2.2.2/32, code: D, via: 10.0.12.2}
    hint: R2 must advertise its Loopback0.
  - id: r1-ping
    template: ping
    device: R1
    params: {target: 2.2.2.2, source: Loopback0}
  # config checks: regex on the running config fetched through the CML API
  - id: r1-cfg-eigrp
    template: config_router
    device: R1
    params: {protocol: eigrp, process: 100}
  - id: r1-cfg-nets
    mode: config
    description: R1 advertises 10.0.12.0/24 and 1.1.1.1/32
    device: R1
    match:
      - '^\s+network 10\.(0\.0\.0|0\.12\.\d+)( [0-9.]+)?\s*$'
      - '^\s+network 1\.(0\.0\.0|1\.1\.1)( [0-9.]+)?\s*$'
    hint: network 10.0.12.0 0.0.0.255 and network 1.1.1.1 0.0.0.0
  - id: r2-cfg-eigrp
    template: config_router
    device: R2
    params: {protocol: eigrp, process: 100}
solution:
  R1: |
    router eigrp 100
     network 1.1.1.1 0.0.0.0
     network 10.0.12.0 0.0.0.255
  R2: |
    router eigrp 100
     network 2.2.2.2 0.0.0.0
     network 10.0.12.0 0.0.0.255
solution_summary: |
  **What was missing:** EIGRP was not enabled on either router.

  **Fix:** on both routers, enable EIGRP AS 100 on the link and on the loopback.

  R1:
  ```
  router eigrp 100
   network 1.1.1.1 0.0.0.0
   network 10.0.12.0 0.0.0.255
  ```
  R2:
  ```
  router eigrp 100
   network 2.2.2.2 0.0.0.0
   network 10.0.12.0 0.0.0.255
  ```

  **Why it works:** the `network` statements enable EIGRP on the matching interfaces. Both routers use
  AS 100 with default K-values, so they form a neighborship and exchange their loopbacks as `D` routes.
hints:
  - The task asks for EIGRP. Which AS number must both routers use?
  - Each router must run EIGRP on the shared link and on its own loopback.
  - "Under `router eigrp 100`: `network 10.0.12.0 0.0.0.255` plus `network <your loopback> 0.0.0.0`."
```

## JSON Schema
```json
{
 "$defs": {
  "Check": {
   "additionalProperties": false,
   "description": "A grading check. Either give command/match/absent/min_success directly, or a\n`template` + `params` (see LAB-AUTHORING.md).",
   "properties": {
    "id": {
     "title": "Id",
     "type": "string"
    },
    "description": {
     "default": "",
     "title": "Description",
     "type": "string"
    },
    "device": {
     "title": "Device",
     "type": "string"
    },
    "mode": {
     "default": "live",
     "description": "live = show/ping over the device console; config = regex on the running config fetched via the CML API",
     "enum": [
      "live",
      "config"
     ],
     "title": "Mode",
     "type": "string"
    },
    "command": {
     "default": "",
     "description": "live only: read-only 'show ...' or 'ping ...' command",
     "title": "Command",
     "type": "string"
    },
    "match": {
     "default": [],
     "description": "Python regexes (multiline: ^ and $ match per line) that must ALL match",
     "items": {
      "type": "string"
     },
     "title": "Match",
     "type": "array"
    },
    "absent": {
     "default": [],
     "description": "Python regexes that must NOT match",
     "items": {
      "type": "string"
     },
     "title": "Absent",
     "type": "array"
    },
    "min_success": {
     "anyOf": [
      {
       "maximum": 100,
       "minimum": 1,
       "type": "integer"
      },
      {
       "type": "null"
      }
     ],
     "default": null,
     "description": "live ping checks: minimum 'Success rate is N percent'",
     "title": "Min Success"
    },
    "points": {
     "default": 1,
     "minimum": 1,
     "title": "Points",
     "type": "integer"
    },
    "hint": {
     "default": "",
     "description": "Shown to the student when the check fails",
     "title": "Hint",
     "type": "string"
    },
    "template": {
     "anyOf": [
      {
       "type": "string"
      },
      {
       "type": "null"
      }
     ],
     "default": null,
     "description": "Optional check template (see LAB-AUTHORING.md)",
     "title": "Template"
    },
    "params": {
     "anyOf": [
      {
       "additionalProperties": true,
       "type": "object"
      },
      {
       "type": "null"
      }
     ],
     "default": null,
     "description": "Parameters for the template",
     "title": "Params"
    }
   },
   "required": [
    "id",
    "device"
   ],
   "title": "Check",
   "type": "object"
  },
  "Endpoint": {
   "additionalProperties": false,
   "properties": {
    "node": {
     "description": "Node name",
     "title": "Node",
     "type": "string"
    },
    "port": {
     "description": "Data port index 0-3 (= %if0%..%if3%)",
     "exclusiveMaximum": 4,
     "minimum": 0,
     "title": "Port",
     "type": "integer"
    }
   },
   "required": [
    "node",
    "port"
   ],
   "title": "Endpoint",
   "type": "object"
  },
  "Fault": {
   "additionalProperties": false,
   "description": "A predefined fault for \"Break my lab\": applied on top of a working (solved) lab so the student\ngets a realistic trouble ticket. `config` is IOS config applied after the solution (use `no ...`\nto remove lines). Optional `checks` are graded in addition to the lab checks while the fault is active.",
   "properties": {
    "id": {
     "description": "Short unique id, e.g. 'r2-wrong-key'",
     "title": "Id",
     "type": "string"
    },
    "title": {
     "description": "Short name of the fault (shown after it is fixed)",
     "title": "Title",
     "type": "string"
    },
    "ticket": {
     "description": "Symptom-only trouble ticket shown to the student (never the cause)",
     "title": "Ticket",
     "type": "string"
    },
    "device": {
     "description": "Device the fault is applied to",
     "title": "Device",
     "type": "string"
    },
    "config": {
     "description": "IOS config applied after the solution, e.g. 'interface %if0%\\n shutdown'",
     "title": "Config",
     "type": "string"
    },
    "explanation": {
     "description": "Markdown: root cause and the exact fix, shown after the fault is fixed or revealed",
     "title": "Explanation",
     "type": "string"
    },
    "hints": {
     "default": [],
     "description": "Progressive hints for this fault, vaguest first",
     "items": {
      "type": "string"
     },
     "title": "Hints",
     "type": "array"
    },
    "checks": {
     "default": [],
     "description": "Extra checks graded while this fault is active",
     "items": {
      "$ref": "#/$defs/Check"
     },
     "title": "Checks",
     "type": "array"
    }
   },
   "required": [
    "id",
    "title",
    "ticket",
    "device",
    "config",
    "explanation"
   ],
   "title": "Fault",
   "type": "object"
  },
  "Input": {
   "additionalProperties": false,
   "description": "A value the lab needs from the student's own network (3.5.0), e.g. the IP address of an ISE VM outside CML.\n`{{NAME}}` anywhere in the lab's text is replaced with the student's value (Lab settings on the lab page).",
   "properties": {
    "name": {
     "description": "Token name, upper case: `{{NAME}}` in the lab text, e.g. ISE_IP",
     "title": "Name",
     "type": "string"
    },
    "label": {
     "description": "Field label on the lab page, e.g. 'ISE IP address'",
     "title": "Label",
     "type": "string"
    },
    "default": {
     "type": "string",
     "description": "Example value: used for offline validation, and in the lab until the student saves one",
     "title": "Default"
    },
    "pattern": {
     "default": "",
     "description": "Optional regex the whole value must match, e.g. an IPv4 address",
     "title": "Pattern",
     "type": "string"
    },
    "help": {
     "default": "",
     "description": "One line under the field: where the value comes from",
     "title": "Help",
     "type": "string"
    },
    "required": {
     "default": true,
     "description": "Building the lab is refused until the student saves a value",
     "title": "Required",
     "type": "boolean"
    }
   },
   "required": [
    "name",
    "label",
    "default"
   ],
   "title": "Input",
   "type": "object"
  },
  "Link": {
   "additionalProperties": false,
   "properties": {
    "a": {
     "$ref": "#/$defs/Endpoint"
    },
    "b": {
     "$ref": "#/$defs/Endpoint"
    }
   },
   "required": [
    "a",
    "b"
   ],
   "title": "Link",
   "type": "object"
  },
  "Node": {
   "additionalProperties": false,
   "description": "A router or switch. `config` is the starting config (hostname is added automatically).",
   "properties": {
    "name": {
     "description": "Node label/hostname: letter first, then letters/digits/_/-, max 31 chars (e.g. R1, SW1)",
     "title": "Name",
     "type": "string"
    },
    "kind": {
     "description": "router -> iol-xe / iosv; switch -> ioll2-xe / iosvl2",
     "enum": [
      "router",
      "switch"
     ],
     "title": "Kind",
     "type": "string"
    },
    "x": {
     "default": 0,
     "description": "Canvas X position in CML",
     "title": "X",
     "type": "integer"
    },
    "y": {
     "default": 0,
     "description": "Canvas Y position in CML",
     "title": "Y",
     "type": "integer"
    },
    "config": {
     "description": "Starting IOS config (no hostname line needed). Use %if0%..%if3% for data interfaces",
     "title": "Config",
     "type": "string"
    },
    "definition": {
     "anyOf": [
      {
       "type": "string"
      },
      {
       "type": "null"
      }
     ],
     "default": null,
     "description": "Optional explicit CML node definition instead of the platform profile's router/switch, e.g. 'nxosv9000' (NX-OS 9000v, ports 0-3 = Ethernet1/1-1/4), 'cat8000v' (3.3.6+, GigabitEthernet1-4) or 'ubuntu' (3.3.6+, ens2-ens5, config = cloud-init #cloud-config user-data; a host that is never graded). Write literal interface names in its config, not %ifN%",
     "title": "Definition"
    }
   },
   "required": [
    "name",
    "kind",
    "config"
   ],
   "title": "Node",
   "type": "object"
  },
  "Step": {
   "additionalProperties": false,
   "description": "One step of a walkthrough lab: why, the exact config per device, how to verify it, and optional checks.",
   "properties": {
    "id": {
     "description": "Short unique id, e.g. 'underlay-ospf'",
     "title": "Id",
     "type": "string"
    },
    "title": {
     "title": "Title",
     "type": "string"
    },
    "explain": {
     "description": "Markdown: what this step builds and why (concepts first, concise)",
     "title": "Explain",
     "type": "string"
    },
    "config": {
     "additionalProperties": {
      "type": "string"
     },
     "default": {},
     "description": "device -> exact config for this step (copy buttons in the UI)",
     "title": "Config",
     "type": "object"
    },
    "verify": {
     "default": [],
     "description": "Verification commands with the expected output",
     "items": {
      "$ref": "#/$defs/Verify"
     },
     "title": "Verify",
     "type": "array"
    },
    "checks": {
     "default": [],
     "description": "Checks run by 'Check this step' (live and/or config)",
     "items": {
      "$ref": "#/$defs/Check"
     },
     "title": "Checks",
     "type": "array"
    },
    "optional": {
     "default": false,
     "description": "Optional step: not needed to complete the walkthrough",
     "title": "Optional",
     "type": "boolean"
    },
    "apply": {
     "default": true,
     "description": "Offer 'Apply this step for me' (push the config over the console)",
     "title": "Apply",
     "type": "boolean"
    },
    "exams": {
     "default": [],
     "description": "Exam objectives this step covers, e.g. ['ENCOR 3.2.b'] (3.3.5+; or exams.yaml `steps:`)",
     "items": {
      "type": "string"
     },
     "title": "Exams",
     "type": "array"
    }
   },
   "required": [
    "id",
    "title",
    "explain"
   ],
   "title": "Step",
   "type": "object"
  },
  "Verify": {
   "additionalProperties": false,
   "description": "A verification command shown in a walkthrough step, with what good output looks like.",
   "properties": {
    "device": {
     "title": "Device",
     "type": "string"
    },
    "command": {
     "description": "Read-only 'show ...' or 'ping ...' command to run on the device",
     "title": "Command",
     "type": "string"
    },
    "expect": {
     "description": "Markdown: what to look for in good output (a short excerpt is fine)",
     "title": "Expect",
     "type": "string"
    }
   },
   "required": [
    "device",
    "command",
    "expect"
   ],
   "title": "Verify",
   "type": "object"
  }
 },
 "additionalProperties": false,
 "description": "One practice lab (ENCOR is the default track).",
 "properties": {
  "id": {
   "description": "Lowercase id: letters, digits, dashes (2-41 chars). Also the folder name",
   "title": "Id",
   "type": "string"
  },
  "type": {
   "default": "challenge",
   "description": "challenge (default): a graded task. walkthrough: a guided build in ordered `steps` (not graded; no faults or exam mode; completion is tracked separately)",
   "enum": [
    "challenge",
    "walkthrough"
   ],
   "title": "Type",
   "type": "string"
  },
  "title": {
   "title": "Title",
   "type": "string"
  },
  "track": {
   "default": "ENCOR",
   "description": "Study track the lab belongs to, e.g. ENCOR (default), CCNA, ENARSI, Data center. The progress dashboard groups by track; the ENCOR exam-domain view uses only ENCOR labs. Needs 2.1.0+: leave it out for ENCOR labs that should also import into older versions",
   "maxLength": 40,
   "minLength": 1,
   "title": "Track",
   "type": "string"
  },
  "blueprint": {
   "description": "Topics. ENCOR labs: 350-401 v1.2 blueprint items, e.g. ['3.2.b']. Other tracks: that exam's topic ids or short topic names, e.g. ['OSPF']",
   "items": {
    "type": "string"
   },
   "title": "Blueprint",
   "type": "array"
  },
  "exams": {
   "default": [],
   "description": "Cisco exam objectives covered, as '<EXAM> <objective>' from cmllab/exams/*.yaml, e.g. ['ENCOR 3.2.b', 'CCNA 3.4']. 3.3.5+ only: for packs that older apps must import, put them in exams.yaml next to lab.yaml instead",
   "items": {
    "type": "string"
   },
   "title": "Exams",
   "type": "array"
  },
  "domain": {
   "description": "Domain or area, e.g. '3.0 Infrastructure - Layer 3' (ENCOR) or 'Routing'",
   "title": "Domain",
   "type": "string"
  },
  "difficulty": {
   "description": "1 (easy) to 5 (hard)",
   "maximum": 5,
   "minimum": 1,
   "title": "Difficulty",
   "type": "integer"
  },
  "platforms": {
   "default": [
    "iol",
    "iosv"
   ],
   "description": "Image profiles the lab supports",
   "items": {
    "enum": [
     "iol",
     "iosv"
    ],
    "type": "string"
   },
   "title": "Platforms",
   "type": "array"
  },
  "summary": {
   "description": "One-line summary for the catalog",
   "title": "Summary",
   "type": "string"
  },
  "nodes": {
   "items": {
    "$ref": "#/$defs/Node"
   },
   "title": "Nodes",
   "type": "array"
  },
  "links": {
   "items": {
    "$ref": "#/$defs/Link"
   },
   "title": "Links",
   "type": "array"
  },
  "task": {
   "description": "Markdown task text shown to the student",
   "title": "Task",
   "type": "string"
  },
  "checks": {
   "default": [],
   "description": "Challenge labs: needs at least one live and one config check. Walkthroughs: leave empty and put the checks in the steps",
   "items": {
    "$ref": "#/$defs/Check"
   },
   "title": "Checks",
   "type": "array"
  },
  "steps": {
   "default": [],
   "description": "Walkthrough labs only: the ordered steps",
   "items": {
    "$ref": "#/$defs/Step"
   },
   "title": "Steps",
   "type": "array"
  },
  "ram_gb": {
   "anyOf": [
    {
     "exclusiveMinimum": 0,
     "maximum": 512,
     "type": "number"
    },
    {
     "type": "null"
    }
   ],
   "default": null,
   "description": "Optional: CML server RAM the lab needs in GB. Default: estimated from the node definitions",
   "title": "Ram Gb"
  },
  "solution": {
   "anyOf": [
    {
     "additionalProperties": {
      "type": "string"
     },
     "type": "object"
    },
    {
     "type": "null"
    }
   ],
   "default": null,
   "description": "Optional reference solution: device -> config lines",
   "title": "Solution"
  },
  "solution_summary": {
   "default": "",
   "description": "Markdown shown after the lab is solved (or on 'Reveal solution'): the root cause / what was missing, the exact fix commands per device, and briefly why it works. Required for new labs; if empty the app generates a fallback from `solution`",
   "title": "Solution Summary",
   "type": "string"
  },
  "hints": {
   "default": [],
   "description": "Ordered progressive hints (vague first, most specific last), revealed one at a time with the Hint button. Never paste the full answer into a hint. If empty, the per-check hints are used in check order",
   "items": {
    "type": "string"
   },
   "title": "Hints",
   "type": "array"
  },
  "faults": {
   "default": [],
   "description": "Optional predefined faults for 'Break my lab' (random troubleshooting practice on the solved lab)",
   "items": {
    "$ref": "#/$defs/Fault"
   },
   "title": "Faults",
   "type": "array"
  },
  "inputs": {
   "default": [],
   "description": "Values from the student's own network (3.5.0), e.g. an ISE server IP: `{{NAME}}` in node configs, task, steps, checks and solution is replaced with the saved value (regex-escaped in match/absent)",
   "items": {
    "$ref": "#/$defs/Input"
   },
   "title": "Inputs",
   "type": "array"
  },
  "author": {
   "default": "",
   "title": "Author",
   "type": "string"
  },
  "version": {
   "default": "1",
   "description": "Content version of the lab, e.g. '1', '2' or '1.1' (default '1'). Raise it whenever you change a published lab, so installed copies show 'Update available' in the library",
   "title": "Version",
   "type": "string"
  }
 },
 "required": [
  "id",
  "title",
  "blueprint",
  "domain",
  "difficulty",
  "summary",
  "nodes",
  "links",
  "task"
 ],
 "title": "CML Lab Builder lab definition",
 "type": "object",
 "$schema": "https://json-schema.org/draft/2020-12/schema",
 "$id": "cml-lab.schema.json"
}
```

Now produce the lab for the request above. Reply with one ```yaml block only.