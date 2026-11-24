# Optional SAPIENT v2 bridge security boundary

24 November 2026. This note covers the optional outbound test/replay bridge added alongside the [implementation report](../SAPIENT_V2_IMPLEMENTATION.md). It is disabled unless an operator sets `SAPIENT_V2_HOST` and `SAPIENT_V2_PORT`.

## Trust boundaries

1. The signed-in browser creates projected JSON from the simulation. The browser and its `real-map-pack` marker are **not trusted evidence** of map provenance, position accuracy, role or node identity.
2. The backend checks the current account session and exact WebSocket Origin, enforces a frame size, four concurrent streams, 32 nodes per stream, safe status interval and bounded outbound queues. Case variants of one UUID share a node slot. The backend checks the decoded content type and marks wire registrations as replay with zero task capacity. It rechecks idle sessions and stops their TCP sessions after sign-out.
3. The TCP destination is fixed by operator environment variables. Browser messages cannot select it. The peer is a controlled test system on a local or closed network. SAPIENT's TCP leg itself supplies no app authentication or encryption.
4. Peer Task messages are reported to the browser and terminate that node stream. They never enter gameplay. Malformed or rejected projected messages are reported by error code without echoing payloads, positions or session tokens into logs.

## Reviewed risks

| Risk | Current treatment | Remaining limit |
|---|---|---|
| Cross-site browser connection and revoked session | Exact Origin and session checks at handshake, per received frame and during idle time. | An authorised account can still send its own claimed traffic. |
| Server-side request forgery | Only the server configuration chooses TCP host and port. | An operator can configure an unsafe destination; restrict it to a test peer. |
| Memory or connection exhaustion | 1 MiB application frame cap, bounded WebSocket count, node count and TCP queue; 1 s queue wait before stopping a failed node. | The server library may allocate a frame before the application rejects it. Sustained high-rate traffic from a signed-in user is not yet rate limited. |
| Misleading protocol identity or location | Projection checks real-map fit shape and supported taxonomy; backend verifies official protobuf syntax and selected field options. | Neither provenance nor actual geographic accuracy is independently attested server-side. Do not connect to an operational network. |
| Leaking sensitive data | No credential or position debug logging; errors contain fixed codes and brief descriptions. | The configured TCP peer receives the simulated geospatial content by design. |

The code quality and security reviews identified and corrected temporary credential debug output, queue stalls, unsafe status intervals, idle session lifetime, goodbye handling and reset/bootstrap ordering. Focused backend tests cover handshake rejection, frame limits, revocation and local TCP sequence. The source review also covered the projection, local validators and CI changes. The optional Dstl checker builds pinned upstream validation sources in a temporary directory and may restore packages from NuGet.

On 24 November 2026 Codex Security's setup check recognised the Windows checkout and resolved `HEAD`. Its managed diff-scan launcher subsequently rejected the worktree and created no scan or report. The Daybreak Blue model invocation was denied access. The security evidence for this update consists of static review and local tests.

Before operational use, bind node identities and role/capability declarations to server-side configuration, verify map pack provenance, set an outbound rate limit, define authenticated transport around the TCP leg, and test peer task handling in a separate live mode. Review these controls again against the exact deployment topology.
