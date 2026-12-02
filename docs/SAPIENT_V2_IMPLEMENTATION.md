# SAPIENT v2.0 implementation evidence

On 24 November 2026 Dstl's v5.2.4 message validator accepted the **recorder-availability replay registration and all four accompanying statuses**. The original one-wave export still had 13 rejected equipment and fusion registrations among its 2,796 messages. **Full SAPIENT v2.0 compliance is unproven.**

## Accepted recorder registration

The status-only fixture describes the software recorder that supplies frames to the replay viewer. It runs the actual simulator from an empty recorder. The viewer can enter replay once the first frame exists. In the default run the frame buffer was empty through step nine, and step ten produced its first frame at **500 ms** of simulated time. The registration declares the measured interval from startup to that frame. Changing the timestep in the regression test moves the first frame and the declared interval together to 750 ms. A reset or loss of the first frame invalidates the measurement. [Simulation step](../frontend/src/sim/simulation.js) · [Replay viewer](../frontend/src/render/replay-view.js) · [Fixture](../frontend/tools/recorder-replay.mjs)

| Pinned Dstl check | Accepted | Result |
|---|---:|---|
| Recorder export | 5 of 5 | One registration, waiting status at 0 ms, ready at 500 ms, periodic status at 5.5 s and goodbye at 6 s |
| Recorder messages after the backend replay transformation | 5 of 5 | The declared settling time matched the first readiness transition. No Dstl issues. |
| Original one-wave export | 2,783 of 2,796 | The 13 registrations had 29 known zero-duration field failures |
| Original edge registrations after replay transformation | 0 of 12 | The 12 registrations had 16 known zero settle-time field failures |

CI requires both recorder checks to pass with zero exceptions. It compares the two original captures against a reviewed list keyed by node, field and Dstl rule. A new failure or missing capture evidence fails CI. The JSON result lists resolved exceptions separately. Remove a resolved entry when its fix is verified so recurrence fails CI. The check also verifies the original capture's manifest and gameplay digest. [CI check](../backend/tools/check_dstl_regressions.py) · [Known failures](../backend/tools/dstl-one-wave-baseline.json)

Run the same checks from the repository root with a local Dstl v5.2.4 harness checkout, .NET 8 SDK and the locked frontend and backend dependencies.

```powershell
$wave = Join-Path $env:TEMP 'sapient-wave.ndjson'
$recorder = Join-Path $env:TEMP 'sapient-recorder.ndjson'
node frontend/tools/capture-sapient-v2.mjs $wave
node frontend/tools/capture-recorder-replay.mjs $recorder
uv --directory backend run --frozen python -m tools.check_dstl_regressions $wave --recorder $recorder --harness C:\path\to\BSI-Flex-335-v2-Test-Harness
```

### Checking a recorder session with a peer

The Dstl result above covers individual messages. To test a session, run the following inside an isolated Windows harness environment after starting its DataAgent and DMM simulator. Use the DataAgent's configured port in place of the example value.

```powershell
uv --directory backend run --frozen python -m tools.check_recorder_peer $recorder --port 9000
```

This exercise accepts the five-message recorder fixture and connects to IPv4 loopback. It requires an addressed, positive registration acknowledgement on each of two connections. It writes the waiting and ready reports on the first connection, deliberately disconnects, then registers again and writes the heartbeat and goodbye on the second. The JSON report records acknowledgements and local writes. To establish processing by Dstl, compare the reported IDs with the DMM or middleware log. A stock Dstl session remains unverified.

A controlled local test peer received the exact registration twice, checked all four received status messages against the bridge-transformed fixture, and observed both connection closures. The final connection carried the goodbye before EOF. The tests also cover rejection, a misaddressed acknowledgement, malformed input, a peer timeout and refusal to send a different fixture. [Peer exercise](../backend/tools/check_recorder_peer.py) · [Loopback tests](../backend/tests/test_recorder_peer.py)

For this milestone, all 588 backend tests passed with 93.59% coverage. All 58 focused frontend tests and all 10 simulation reference and regression tests passed. An earlier combined run timed out starting the export UI test worker. Fresh runs completed each affected suite. The production build, workflow lint and dependency lock check passed. The one-wave gameplay digest was `f787a943` and the export SHA-256 matched the earlier capture byte for byte.

## Implemented boundary

| Part | Implemented behaviour | Limit |
|---|---|---|
| Pure projection | Copies internal envelopes, maps supported Table 96 classes to `sapient_core:` names, maps game motion to Table 97 behaviour plus declared metadata, and gives typed errors and mapping warnings. | Some class detail is discarded. Per-instance classification capability and every conditional field have not been proven. |
| Geographic gate | Requires the active real map pack's coordinate fit and WGS84 height offset before export or stream. | The browser supplies the pack marker to the backend; the server cannot independently verify map provenance or position accuracy. |
| Export | Messages tab keeps the existing game export and adds **Export v2** for projected protobuf JSON from the retained log. **V2 report** separately downloads conversion counts and warnings. | The game retains at most 5,000 entries. Export is not a complete session after older registrations roll off. |
| Complete test capture | CI captures a full one-wave run on a synthetic, real-coordinate pack. The fixture requires all eight expected projected message types and checks the two deliberate exclusions. The Python checker audits the captured messages in order. | The fixture covers one scenario. A retained browser export can lose the start of a session. |
| Optional transport | When the operator sets `SAPIENT_V2_HOST` and `SAPIENT_V2_PORT`, a signed-in, same-origin WebSocket can relay projected edge-node registration, status and detection messages to separate TCP sessions. The backend uses official protobuf bytes with a four-byte little-endian length prefix, awaits registration acceptance, and retries lost connections. | Disabled by default. Simulated timestamps are preserved; there is no independent periodic status while play is paused. External tasks do not affect the game; fusion and internal task/alert exchanges are not bridged. Use only a controlled test peer. |

Official protobuf source: Dstl [`BSI_Flex_335_v2.0_SAPIENT`](https://github.com/dstl/SAPIENT-Proto-Files/tree/BSI_Flex_335_v2.0_SAPIENT), commit `244a741c13bcee628f84944aef91e4a66854bd7d`. The vendored `.proto` sources and generated Python code are under `backend/proto/sapient_msg/` and `backend/sapient_msg/`; their Apache 2.0 attribution is in `backend/proto/LICENCE.txt`.

## Reproduce the complete projection check

From `frontend/`:

```powershell
$env:NODE_OPTIONS = '--max-old-space-size=4096'
node tools/capture-sapient-v2.mjs C:\path\to\capture.ndjson
```

From `backend/`:

```powershell
uv run --frozen python tools/validate_sapient_v2.py C:\path\to\capture.ndjson --manifest C:\path\to\capture.ndjson.report.json
```

The 24 November fixture run produced **2,798** internal messages. **2,796** were projected and parsed with no issues under the validator's stated scope. One deliberately malformed detection and its game-only JSON `Error` packet were excluded. The capture included 13 registrations, 1,190 status reports, 1,348 valid detection reports, 105 tasks, 93 task acknowledgements, and alert traffic. The game's bounded log also held all 2,798 in this short run, but the listener is independent of that limit. Projection warnings recorded 131 omitted classifications, 1,217 omitted class details and 446 game motion mappings. The capture digest was `f787a943`.

The Python checker observed registration, addressed acceptance and initial status for all 13 nodes. It checks identifiers, protobuf timestamps, enum values, unique report IDs, declared modes and the classification paths supported by this game profile. It checks reports after a recorded rejection or goodbye. The checker uses the parsed protobuf so snake_case and camelCase JSON fields have the same interpretation.

The fixture writes a SHA-256 digest, projected count and exclusion counts in its companion report. Passing that report to `--manifest` detects later truncation or edits, including loss of the tail after every node has registered. Without the manifest, the checker reports file integrity as unchecked.

For a retained browser export, run `uv run --frozen python tools/validate_sapient_v2.py capture.ndjson --partial`. Exit 0 means all selected checks passed for the evidence present. Exit 1 means a check failed. Exit 2 in partial mode means missing records left the result incomplete. The JSON report includes the first relevant line for each issue or missing piece of evidence. These checks do not measure transport timing or map accuracy.

## Independent Dstl result

From the repository root, run the following with Python, Git, .NET 8 SDK and a local checkout of Dstl's v2 harness. The checker builds Dstl's pinned validator and protobuf definitions in a temporary directory. A first build may restore NuGet packages.

```powershell
python backend/tools/validate_dstl_capture.py C:\path\to\capture.ndjson --harness C:\path\to\BSI-Flex-335-v2-Test-Harness
```

| Check | Result on the one-wave export |
|---|---|
| Protobuf JSON parse | 2,796 of 2,796 parsed |
| Dstl per-message validation | 2,783 accepted. All 13 registrations failed. |
| Reason for all failures | 17 mode settle times and 12 command completion times were explicitly zero. Dstl's duration rule rejects zero. |
| Input SHA-256 | `4754cfa0f12a22c6030a72a3e1f346eecbfb8972c78f8c028f19b999826d1f30` |

The V2 report records one `DSTL_ZERO_DURATION` warning per affected registration, with the source sequence, node and field paths. The export preserves the durations recorded by the simulator. BSI Table 21 requires a value and describes a typical range. Tables 27 and 57 require the settle and completion durations respectively. No alternative timing has been established for these instantaneous simulated events. The registration ICD string is `BSI Flex 335 v2.0`. Underscores belong to the protobuf file's version option. [BSI Flex 335 v2.0](https://www.bsigroup.com/siteassets/pdf/en/insights-and-media/insights/brochures/bsi-flex-335.pdf) · [Dstl duration validator](https://github.com/dstl/BSI-Flex-335-v2-Test-Harness/blob/6a2999d70d761d224914ddd8fa3f663af5005be0/SapientServices/Data/Validation/DurationValidator.cs)

The same checker accepted all 37 positive fixtures and rejected all 193 negative fixtures distributed with the pinned harness. The independent run tested individual saved messages. End-to-end interoperability with the Dstl harness remains untested.

## Earlier replay validation checks

- All 552 backend tests passed with 93.59% coverage. The run reported the existing Starlette/httpx deprecation and SQLite resource warnings.
- The full frontend run passed 3,365 of 3,368 tests across 146 passing files and one failing file. Three export UI assertions received the earlier confirmation text because the run started before the final UI edit. A fresh run of the complete affected file and both adjacent v2 suites passed all 55 tests against the final source.
- Focused coverage of the projection modules reached 95.56% of statements, 94.31% of branches and 100% of lines and functions.
- The production frontend built. The workflow passed actionlint 1.7.12, and the backend dependency lock check passed.
- CI now checks the complete fixture against its manifest and the reference simulation digest `f787a943`. Both checks passed locally.

## Earlier implementation baseline

- Full frontend suite: **147 files, 3,326 tests passed**, including deterministic reference runs. The default simulation code and pinned digests were not changed.
- Frontend production build: **passed**. Focused v2 projection, stream and export UI tests: **passed**.
- Focused projection coverage: **93.08% statements, 90.15% branches, 100% functions and lines**. The v2 projection is included in the frontend coverage configuration for subsequent full CI runs.
- Full backend gate after the final bridge hardening: **512 tests passed; 93.39% coverage**, exceeding the 90% threshold. Two existing warnings were reported (Starlette/httpx deprecation and an SQLite resource warning).
- `git diff --check` and `uv lock --check`: **passed**. The official proto revision is pinned and attributed.

An attempted full frontend coverage run was interrupted after the host clock jumped forward; two unrelated existing tests reported timeouts during that run. It was stopped and replaced by the complete uninstrumented frontend run above plus separate focused projection coverage. No full frontend coverage percentage is claimed for this branch.

## Use the optional test stream

The backend reads only the operator-configured destination, not a browser-supplied host. Set both variables before starting the backend, for example to a local test peer:

```powershell
$env:SAPIENT_V2_HOST = '127.0.0.1'
$env:SAPIENT_V2_PORT = '9000'
uv run --frozen python -m app
```

Sign in, select a real map pack and choose **Start v2 stream** in the Messages tab. The browser bootstraps active edge nodes only when their registration and status are still retained, then sends new edge-node observations. It reports missing bootstrap entries and stops on a run reset, transport loss or backpressure. Stop the stream before changing the peer. With the variables absent, the endpoint is disabled.

The stream is suitable for a local or closed staging test peer. Any signed-in user can currently assert node IDs, coordinates and a real-map marker in projected JSON. The backend checks syntax and session access, but it cannot attest those claims. Do not connect it to an operational SAPIENT network until node identity, role authorisation and pack provenance are bound and verified server-side. The TCP leg itself follows SAPIENT and has no app-level authentication or encryption.

## Remaining work for a full claim

The [requirements matrix](SAPIENT_V2_REQUIREMENTS.md) assesses the original browser bus; it is not a sign-off for this output boundary. The [conformance plan](SAPIENT_CONFORMANCE_PLAN.md) separates output improvements from full-node work. At present, full conformance remains **unproven for every role** because:

1. The outbound bridge does not receive, acknowledge and apply external tasks to a live-mode sensor or effector, and its simulated clock is not synchronised live UTC.
2. The fusion node does not consume peer registrations, status and detections; it still reads game-only state for decisions.
3. File exports describe the simulation's internal capabilities. On the wire, the bridge labels registrations as replay, declares zero concurrent tasks in every mode, and omits executable commands and active-task references. The pinned schema requires a region type and coordinate format. The replay registration explicitly states that the bridge accepts no external commands or region tasks.
4. Dstl's v2 test harness has not been run against the bridge. Complete clause-by-clause, coordinate, sequencing, capability, failure-recovery and independent interoperability evidence is still required.
5. While the replay bridge reconnects TCP, its initial status factory currently holds the browser's last simulated status. A live mode must issue a fresh status ID and truthful current state on each new session, including while the simulation is paused.

Dstl's v5.2.4 DataAgent can run with its database disabled. The stock listener binds all host interfaces, and a separate Windows DMM simulator supplies the registration acknowledgement. No project-owned isolated Windows environment was available for a full peer exchange. A database-backed run also needs PostgreSQL 12. [Pinned harness](https://github.com/dstl/BSI-Flex-335-v2-Test-Harness/tree/6a2999d70d761d224914ddd8fa3f663af5005be0) · [Listener](https://github.com/dstl/BSI-Flex-335-v2-Test-Harness/blob/6a2999d70d761d224914ddd8fa3f663af5005be0/SapientServices/SapientServer.cs#L261) · [Acknowledgement](https://github.com/dstl/BSI-Flex-335-v2-Test-Harness/blob/6a2999d70d761d224914ddd8fa3f663af5005be0/SapientDmmSimulator/SapientDmmSimulator/TaskForm.cs#L384)
