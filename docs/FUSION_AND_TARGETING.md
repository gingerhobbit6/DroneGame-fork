# Fusion and targeting

How the fusion node turns noisy sensor reports into tracks, decides what each track is and how urgent it is, points cameras, switches jammers and assigns weapons, and how well that automatic targeting performs when measured against the truth. It is for a defence reader who wants to know what the numbers mean and how far to trust them, and for a developer who wants to change the rules. The messages themselves are in [SAPIENT.md](SAPIENT.md); how sensors detect and how shots work are in [PHYSICS_AND_PROPAGATION.md](PHYSICS_AND_PROPAGATION.md).

Config stores money in US dollars; this document shows it as the game does, in pounds at 0.75 ([`economy.js:26`](../frontend/src/sim/economy.js#L26)).

## Contents

- [The pipeline](#the-pipeline)
- [How detections arrive](#how-detections-arrive)
- [Association](#association)
- [The Kalman filter](#the-kalman-filter)
- [Track states](#track-states)
- [Bearing-only fixes](#bearing-only-fixes)
- [Classification](#classification)
- [Threat evaluation](#threat-evaluation)
- [Camera cueing](#camera-cueing)
- [Jammers](#jammers)
- [Weapon-target assignment](#weapon-target-assignment)
- [Reloads, salvoes and deconfliction](#reloads-salvoes-and-deconfliction)
- [Kill reports and kill confirmation](#kill-reports-and-kill-confirmation)
- [Truth and belief](#truth-and-belief)
- [Measured performance](#measured-performance)
- [Limits and simplifications](#limits-and-simplifications)
- [Where this lives in the code](#where-this-lives-in-the-code)

## The pipeline

```mermaid
flowchart LR
  scan["Sensor scan<br/>chance of detection,<br/>noise, false alarms"] -- "detection_report,<br/>delayed or lost" --> assoc["Associate<br/>(statistical gate)"]
  assoc -- "match" --> kf["Kalman update"]
  assoc -- "no match, has range" --> newt["New tentative track"]
  assoc -- "no match, bearing only" --> cand["Bearing candidates"]
  cand -- "two bearings cross" --> newt
  kf --> life["Track states<br/>tentative, confirmed,<br/>coasting, dropped"]
  newt --> life
  life --> fused["Fused detection_report<br/>and alerts to the C2 GUI"]
  life --> task["Tasking pass, once a second"]
  task --> cam["Cue cameras (look_at)"]
  task --> jam["Switch jammers (mode_change)"]
  task --> wta["Pair effectors (Engage)"]
  wta --> eff["Effector checks what is really there, fires"]
  eff --> kill["Kill reported, then confirmed by the sensors"]
  cam -. "closer look names the drone" .-> scan
```

The simulation moves in fixed steps of 0.05 s ([`simulation.js:29`](../frontend/src/sim/simulation.js#L29)). In each step the network does its work in this order ([`network/index.js:35`](../frontend/src/sim/network/index.js#L35)):

1. Messages that have now arrived are acted on (a report fed to the tracker, a task carried out).
2. Each sensor whose report interval has passed scans; every node sends a status report every 5 s.
3. The tracker drops stale tracks and updates coasting flags ([`tracker.js:245`](../frontend/src/sim/tracker.js#L245)).
4. Track estimates, speed, closing rate, airframe and loitering are refreshed ([`fusion.js:21`](../frontend/src/sim/network/fusion.js#L21)).
5. Engagement requests that have lapsed are cancelled, kill reports are checked, track alerts are raised and, once a second, fused reports go to the C2 GUI.
6. Once a second ([`world.js:90`](../frontend/src/sim/config/world.js#L90)) the fusion node checks contact with every node and runs the tasking pass.

## How detections arrive

Each sensor scans at its own interval: 1 s for radars, RF detectors, acoustic sensors and the perimeter sensor, 0.5 s for cameras (each system's `sapient.interval`, listed in [SENSORS.md](SENSORS.md)). In a scan each drone is detected with a probability that falls off steeply beyond the sensor's reach for that drone, and a sensor raises a false alarm with its own chance per scan ([`sensors.js:196`](../frontend/src/sim/network/sensors.js#L196)). How reach and the chance of detection are worked out is in [PHYSICS_AND_PROPAGATION.md](PHYSICS_AND_PROPAGATION.md).

A detection is measured with Gaussian noise ([`sensors.js:133`](../frontend/src/sim/network/sensors.js#L133)). The standard deviations are the sensor's `sapient.noise` (degrees of azimuth and elevation, metres of range) multiplied by an error scale that grows as the signal weakens: `k = min(8, hypot(1, 2 × (range / reach)^p))`, with `p = 2` for radar and 1 for other sensors ([`site-range.js:68`](../frontend/src/sim/site-range.js#L68)). At the edge of its reach a sensor's errors are about 2.2 times its quoted noise. The report carries those error figures, so the fusion node knows how good each measurement is.

Measurements come in three shapes, set by which noise figures a sensor has:

| Shape | Sensors | What it fixes |
|---|---|---|
| Range, azimuth and elevation | radars, the perimeter sensor | a point in 3D, with an error ellipsoid long along the line of sight or across it |
| Azimuth and elevation, no range | cameras, the medium acoustic sensor | a line of sight in 3D |
| Azimuth only | RF detectors, the small and large acoustic sensors | a vertical plane through the sensor |

A fourth case, range and azimuth with no elevation (a 2D radar), is handled by the tracker ([`tracker.js:141`](../frontend/src/sim/tracker.js#L141)) but no catalogue sensor uses it.

An acoustic sensor hears where the drone was when the sound left it, range / 343 s ago ([`sensors.js:24`](../frontend/src/sim/network/sensors.js#L24)). A report reaches the tracker only when the communications model delivers it, and it is applied at the time it was measured, not the time it arrived ([`fusion.js:12`](../frontend/src/sim/network/fusion.js#L12)).

False alarms appear at a random direction and range inside what the sensor covers (a camera only inside its current view), with a confidence of 0.3 to 0.5 and the classification `Unknown` at 0.4 ([`sensors.js:114`](../frontend/src/sim/network/sensors.js#L114)). The fusion node is not told which reports are false alarms.

## Association

The fusion node is never told which drone a report came from. Each measurement is matched to the nearest existing track inside a statistical gate ([`tracker.js:161`](../frontend/src/sim/tracker.js#L161)):

- Every track is predicted forward to the measurement time.
- The measurement is turned into a point `z` and covariance `R` in east, north, up metres (below).
- The squared Mahalanobis distance `d² = yᵀ S⁻¹ y` is computed, with innovation `y = z − predicted position` and `S = P_pos + R`. (The Mahalanobis distance measures how far off a measurement is in units of the combined uncertainty.)
- The track with the smallest `d²` below the gate of 14.2 wins. 14.2 is the chi-square value for three degrees of freedom at about 99.7% ([`tracker.js:56`](../frontend/src/sim/tracker.js#L56)).
- A track takes at most one measurement from each scan of each sensor.

This is greedy nearest-neighbour association: each report is decided on its own, as it arrives. Close targets can swap tracks or share one, and a wide gate on a vague measurement lets it update the wrong track.

For a measurement with range, `z` is the measured point and `R` is an ellipsoid with the range error along the line of sight and range × angle error across it ([`tracker.js:47`](../frontend/src/sim/tracker.js#L47), [`tracker.js:146`](../frontend/src/sim/tracker.js#L146)). For a bearing-only measurement, `z` is placed on the line of sight at the point nearest the track's prediction, with a standard deviation of 4,000 m along the line (`bigSigma`, "unknown") and distance × angle error across it; with no elevation the vertical deviation is also 4,000 m ([`tracker.js:151`](../frontend/src/sim/tracker.js#L151)). So a bearing pulls a track sideways onto its line but says nothing about range.

## The Kalman filter

Each track is a constant-velocity Kalman filter (a recursive estimator that blends a motion model with noisy measurements, weighting each by its uncertainty) over position and velocity in metres east, north and up ([`tracker.js:82`](../frontend/src/sim/tracker.js#L82)).

| Item | Value | Where |
|---|---|---|
| State | position (3) and velocity (3), m and m/s | [`tracker.js:119`](../frontend/src/sim/tracker.js#L119) |
| Motion model | constant velocity: position += velocity × dt | [`tracker.js:93`](../frontend/src/sim/tracker.js#L93) |
| Process noise | white acceleration of 6 m/s² on each axis (`accel`): adds q·dt³/3 to position variance, q·dt²/2 to the cross term and q·dt to velocity variance, q = 36 m²/s⁴ | [`tracker.js:57`](../frontend/src/sim/tracker.js#L57), [`tracker.js:85`](../frontend/src/sim/tracker.js#L85) |
| Initial position covariance | the first measurement's `R`, or the crossing's covariance for a bearing fix | [`tracker.js:227`](../frontend/src/sim/tracker.js#L227) |
| Initial velocity | zero, with a standard deviation of 45 m/s (`velSigma`) | [`tracker.js:58`](../frontend/src/sim/tracker.js#L58) |
| Measurement model | position only (H = [I 0]); each measurement's `R` as above | [`tracker.js:104`](../frontend/src/sim/tracker.js#L104) |
| Height with no measurement | 60 m above the sensor, standard deviation 150 m (`flatHeight`, `flatSigma`) | [`tracker.js:66`](../frontend/src/sim/tracker.js#L66) |

The update is the standard one: gain `K = P Hᵀ S⁻¹`, state += `K y`, covariance reduced by `K H P` ([`tracker.js:104`](../frontend/src/sim/tracker.js#L104)). The filter does not use the radar's measured Doppler velocity; velocity comes only from successive positions.

A track's reported error (`estErr`, drawn as the ring round a track) is the root mean square of the position standard deviations, horizontal only for a track with no measured height, combined with ½ × 6 m/s² × t² for the t seconds since its last update ([`tracker.js:117`](../frontend/src/sim/tracker.js#L117), [`tracker.js:257`](../frontend/src/sim/tracker.js#L257)). A track is "flat" until a measurement with elevation updates it; a flat track's height is a guess, so distances to it are measured across the ground only.

## Track states

| State | Rule | Value |
|---|---|---|
| Tentative | made by one ranged measurement, or by two crossing bearings | |
| Confirmed | at least `confirmHits` updates, and either a range measurement or `confirmSensors` different sensors (two bearings always cross somewhere) | 3 hits; 3 sensors ([`tracker.js:239`](../frontend/src/sim/tracker.js#L239)) |
| Coasting | a confirmed track no sensor has updated for `coastAfter` | 1.6 s |
| Dropped, tentative | no update for `tentativeTimeout` | 2.5 s |
| Dropped, confirmed or coasting | no update for `confirmedTimeout` | 5 s |
| Unmatched bearing kept for a crossing | `candidateLife` | 3 s |

The values are in [`tracker.js:55`](../frontend/src/sim/tracker.js#L55). The timeouts are for sensors that report about once a second; each sensor stretches them by its own interval if it is slower than 1 s, and a track drops only when every sensor that fed it has gone quiet for that long ([`tracker.js:72`](../frontend/src/sim/tracker.js#L72)). No catalogue sensor reports less often than once a second, so in practice the stretch is 1.

A coasting track is still reported and still drawn (dimmer), but only confirmed tracks are offered to effectors and cameras ([`fusion.js:19`](../frontend/src/sim/network/fusion.js#L19)). Jammers are the exception: a networked jammer is switched on for a coasting track as well as a confirmed one (see [Jammers](#jammers)). When a track is first confirmed it gets a short name (`T1`, `T2` and so on) and a "New track" alert.

## Bearing-only fixes

A bearing-only measurement that matches no track cannot start one alone. It is kept as a candidate, and the next bearing from a different sensor is tested against every candidate ([`tracker.js:194`](../frontend/src/sim/tracker.js#L194)):

- The two lines are crossed at their closest approach, in 3D if both have elevation, otherwise across the ground ([`tracker.js:177`](../frontend/src/sim/tracker.js#L177)).
- Lines within about 1.8° of parallel give no fix (`1 − cos² < 0.001`), nor does a crossing behind either sensor.
- A crossing more than 1.5 times either sensor's reach away is ignored ([`tracker.js:192`](../frontend/src/sim/tracker.js#L192)).
- The miss distance between the lines must be under 2.5 × (range × angle error, summed over both) + 40 m, and the closest crossing wins ([`tracker.js:200`](../frontend/src/sim/tracker.js#L200)).
- The new track's position error is the largest of 60 m, 4% of the longer range and the miss distance; with no elevation from either, its height is the sensors' mean height + 60 m with a 150 m error ([`tracker.js:205`](../frontend/src/sim/tracker.js#L205)).

The candidate used is removed so one bearing cannot start two tracks. Two drones seen by two direction finders give four crossings, two of them wrong: this is the classic way a bearing-only network makes ghosts, and the game reproduces it. The renderer draws unclaimed bearings as rays from the sensor so the player can see it happen.

## Classification

Sensors classify on their own, and the fusion node keeps the most detailed answer it has heard. Classifications are a tree in the SAPIENT form: `Air Vehicle`, then `UAV` (level 1), then the airframe (level 2: `Multirotor` or `Fixed wing`), then the model (level 3) ([`sensors.js:94`](../frontend/src/sim/network/sensors.js#L94)).

| Sensor | What it reports for a real drone |
|---|---|
| Camera | Air Vehicle 0.95, UAV 0.9; the airframe once the drone covers 8 pixels (0.85) or 13 (0.95); the model at 13 pixels (0.9). Pixels across = 4 × reach / range ([`camera-model.js:8`](../frontend/src/sim/camera-model.js#L8)) |
| RF detector with a library | Air Vehicle 0.85, UAV 0.8; the airframe (0.9) if its library knows the drone's link family; the model (0.9) as well for a commercial (DJI or Autel) link |
| RF detector with no library | Unknown 0.5 |
| Radar with micro-Doppler, inside half its reach | Air Vehicle 0.8, UAV 0.7, airframe 0.6 ([`sensor-model.js:29`](../frontend/src/sim/sensor-model.js#L29)) |
| Other radars, the perimeter sensor | Air Vehicle 0.7, UAV 0.55 |
| Acoustic | Air Vehicle 0.7, UAV 0.6 |
| Any false alarm | Unknown 0.4 |

Fusion is simple: a track keeps the classification with the deepest tree it has received, replaced only by one at least as deep ([`fusion.js:16`](../frontend/src/sim/network/fusion.js#L16)). Confidences are carried but not combined, and nothing ever lowers a classification. The track's airframe and model are read from levels 2 and 3 ([`fusion.js:29`](../frontend/src/sim/network/fusion.js#L29)). When a sensor does name a real drone, the name is always right: a wrong classification can only reach a track through association, when a report from one drone updates another drone's track.

## Threat evaluation

The fusion node judges a track from what its sensors have named, never from the real drone, using a threat library built from the drone catalogue ([`threats.js:15`](../frontend/src/sim/network/threats.js#L15)):

- A named model brings its own figures. A named airframe brings the average of the drones of that airframe the enemy is known to send (the attack mix, `state.attack`, [`simulation.js:63`](../frontend/src/sim/simulation.js#L63)). An unnamed track is judged as the average of everything the enemy sends.
- **Harm** is the drone's `damage`. A spotter does no damage itself, so its harm is its `spotBonus` × the mean damage of the strike drones ([`threats.js:20`](../frontend/src/sim/network/threats.js#L20)).
- **Breakable** is true only if every drone it could be has a radio control link with jam resistance below 1 ([`threats.js:9`](../frontend/src/sim/network/threats.js#L9)). This decides whether the fusion node may hold fire for a jammer.
- **Bands** are every link band it could use: control, video and satellite navigation. This decides which jammers are switched on.

**Urgency** orders tracks: distance to the defended area / max(speed, 10 m/s) / max(harm, 1) ([`tasking.js:37`](../frontend/src/sim/network/tasking.js#L37)). The lower, the sooner it must be dealt with. The distance is to the outline of a drawn area if there is one, otherwise to the station ([`core.js:76`](../frontend/src/sim/network/core.js#L76)). The code ranks by speed rather than closing speed on purpose: a velocity built from bearings can point anywhere, and emitter-seeking drones head for systems further out, so ranking by closing speed lost the radar sooner in testing (the comment in the code records 4 of 6 mixed runs letting strikes through).

Other judgements:

| Judgement | Rule | Value |
|---|---|---|
| Leaving | closing on the site faster than −10 m/s and not heading for the site or any of your systems at more than 10 m/s ([`tasking.js:51`](../frontend/src/sim/network/tasking.js#L51)) | `minClosing` 10 m/s |
| Loitering, "probable spotter" | moving at 8 m/s or more, with less than 0.3 of its speed towards or away from the site, for 10 s, outside any drawn area ([`fusion.js:56`](../frontend/src/sim/network/fusion.js#L56)) | `loiterAfter` 10 s |
| Warning alert | track within 2,500 m of the site | `warnZone` |
| Critical alert | track within 800 m | `critZone` |

The values are in [`world.js:88`](../frontend/src/sim/config/world.js#L88).

## Camera cueing

Radar and RF find things; a camera has a narrow view and must be told where to look. In each tasking pass every camera that is not busy is sent a SAPIENT `look_at` task for the most useful confirmed track it can reach (within 1.3 times its zoomed reach) ([`cameras.js:8`](../frontend/src/sim/network/cameras.js#L8)):

- Unclassified tracks come first, nearest the site first; a classified track scores 1,000,000 m worse ([`cameras.js:22`](../frontend/src/sim/network/cameras.js#L22)).
- A track it has looked at in the last 4 s is skipped. A classified track is looked at again only if it is close enough for the model to be named.
- The camera turns at its slew rate once the task arrives, zooms to its track view and dwells for its `dwell` time. A look to name a model is cut short by a new unclassified track.
- For a flat track (no measured height) the camera starts at the guessed height, then steps up one view at a time, three looks at each, to the angle that reaches 500 m above the camera at the track's range or 45°, whichever is lower, then starts again at the horizon ([`sensors.js:222`](../frontend/src/sim/network/sensors.js#L222)).
- With nothing to look at, it is sent a `mode_change` back to `Search` and sweeps, facing away from what is defended.

## Jammers

A networked jammer is switched to `Jam` by a SAPIENT `mode_change` task when any confirmed or coasting track it reaches and faces could use a band it jams, and back to `Standby` when none does ([`tasking.js:214`](../frontend/src/sim/network/tasking.js#L214)). Tentative tracks and tracks on kill watch do not count. A coasting track counts so that a track that has missed a scan or two does not switch the jammer off and on again. The mode changes when the task arrives. A jammer with `trigger: 'receiver'` switches itself on what its own receiver hears, and stops to listen after 2.5 s of hearing nothing (`LOOK`, an assumption, [`tasking.js:18`](../frontend/src/sim/network/tasking.js#L18)); one with `trigger: 'manual'` follows the player. A sector jammer on a pan-and-tilt head is turned onto the most urgent track it could jam, at once and without a SAPIENT task (a recorded shortcut at [`tasking.js:223`](../frontend/src/sim/network/tasking.js#L223)).

**Soft kill first.** An interceptor or missile launcher is not offered a track that a jammer should be left to deal with ([`tasking.js:94`](../frontend/src/sim/network/tasking.js#L94)). The track is left to the jammers when all of these hold:

- the track is named to its model (by a camera or an RF library), that model has a radio control link jamming can break, and a networked jammer that jams that band and can follow that link is available (one switched by its own receiver must already be jamming);
- it is not yet inside the 800 m critical zone;
- its path to the site spends at least `softKillWait` (10 s) inside a jammer's reach before reaching the critical zone, judged over the real ground between them;
- a jammer has not already had it for more than 10 s;
- that model has not outlasted the jammers in more than half of at least 3 holds this run (the fusion node learns, as a crew would, [`tasking.js:90`](../frontend/src/sim/network/tasking.js#L90)).

## Weapon-target assignment

Once a second the tasking pass decides what every networked effector does ([`tasking.js:239`](../frontend/src/sim/network/tasking.js#L239)). Systems with `networked: false` are worked by their crews and are never tasked ([`crew.js`](../frontend/src/sim/crew.js)).

**An effector already engaged** first checks its task. It reports and drops the task if it can no longer fire, if its target is dead (and starts a kill watch), if the track has gone, if the track has left its envelope or if the track is leaving. Otherwise it looks for the most urgent track it could take, passing over any track another effector already holds outside the 800 m critical zone (the same one-effector-a-track rule as pairing); it switches only if that track's urgency score is at most 75% of its current target's (`retaskGain` 0.25), or freely if the rounds already in the air are enough for the current one ([`tasking.js:287`](../frontend/src/sim/network/tasking.js#L287)). A switch sends `CONTROL_STOP` for the old task, then a new `Engage`.

**Free effectors** are paired with tracks in order of urgency ([`tasking.js:305`](../frontend/src/sim/network/tasking.js#L305)):

1. A track already being engaged is skipped unless it is inside the 800 m critical zone, where every effector that can takes it on.
2. Of the free effectors that can take the track, those with at least half the best chance of a kill (`FAIR` 0.5) are kept.
3. The one with the lowest expected cost per kill wins: shot cost / chance of a hit, or for a beam, shot cost × seconds to burn a drone of the model's hit points (20 if unknown) ([`tasking.js:296`](../frontend/src/sim/network/tasking.js#L296)). This is why a gun or laser takes a quadcopter before a missile does.
4. If that effector refuses the task, or the task is lost on the network, the track stays open to the other free effectors and the refused effector may be paired with another track in the same pass.
5. Repeat until no pairing is made.

The chance used is the game's own hit chance with the target's evasion unknown (taken as 1), at the distance to the track's estimate, including the penalty for the track's error ([`hit-chance.js:34`](../frontend/src/sim/hit-chance.js#L34)).

**What an effector can take** ([`tasking.js:293`](../frontend/src/sim/network/tasking.js#L293), [`tasking.js:187`](../frontend/src/sim/network/tasking.js#L187)):

- the track's estimate is between its minimum range and its range, and the track is not leaving;
- the track is not on kill watch (a kill has been reported and the sensors have not yet had their say);
- a flying round (interceptor or missile) could meet the track at its estimated speed within the round's range ([`tasking.js:176`](../frontend/src/sim/network/tasking.js#L176));
- the effector has not been refused that track by the operator, has no approval request waiting, is not in its 3 s back-off after a rejection for that track (`rejectBackoff`), and the track is not on a 10 s hold after an effector found nothing there (`emptyHold`);
- the airframe is one it engages (an unnamed track is always offered, and the effector can refuse it);
- for an interceptor or missile, the track is not being left to the jammers;
- for a launcher with `engagePolicy: 'fixed-wing'` (the missile in these laydowns): a fixed-wing track, or an unnamed track inside the critical zone that nothing else is engaging. A known multirotor is never worth the round ([`tasking.js:196`](../frontend/src/sim/network/tasking.js#L196)); The large missile and Sky Sabre (`lastDitch: false`) take fixed-wing tracks only, with no close-in exception.
- rounds already in the air at the target are not enough on their own.

**Engagement authority.** With authority `auto` the fusion node engages by itself. With `costly` it asks the operator first for a shot costing at least $50,000 (£37,500), and with `all` for every engagement. The request is a SAPIENT alert and the answer an alert acknowledgement; it lapses after 20 s, after which that effector may ask again about that track 10 s later. An operator's rejection rules that effector out for that track for good ([`authority.js:33`](../frontend/src/sim/network/authority.js#L33)). An approval is acted on only if the engagement still makes sense ([`tasking.js:328`](../frontend/src/sim/network/tasking.js#L328)). How this sits outside the standard is in [SAPIENT.md](SAPIENT.md#where-the-game-departs-from-the-standard).

**The effector's answer.** The `Engage` task names the track. The effector looks for a real drone within 300 m of the track's estimate (`acquireRadius`); with none it rejects the task with "nothing found at the cued position" and the track goes on its 10 s hold ([`tasking.js:143`](../frontend/src/sim/network/tasking.js#L143)). It also rejects a target out of range or out of sight (measured to the real drone), a type it cannot engage (permanently), and a shot the budget cannot pay for or a launcher that is reloading ([`simulation.js:71`](../frontend/src/sim/simulation.js#L71)). Once it accepts, it acts when the task arrives over the network, and it then fires at the real drone it found.

## Reloads, salvoes and deconfliction

- **Reloads.** A launcher that cannot fire (reloading, or out of rounds) gives up its task with `TASK_STATUS_FAILED` and is offered nothing until it can fire again. The fusion node reads the magazine directly rather than from a status report (a recorded shortcut at [`tasking.js:255`](../frontend/src/sim/network/tasking.js#L255)). Large systems reload only after the wave ([`magazine.js:11`](../frontend/src/sim/magazine.js#L11)); magazines are in [EFFECTORS.md](EFFECTORS.md).
- **Salvoes.** A guided launcher holds fire while the rounds already flying at its target could kill it and there is time to see the result and fire again (the drone needs more than twice the round's flight time plus the launcher's cooldown to reach the site). When there is not, it keeps firing until the rounds in the air have an 80% chance that one works (`SALVO_ASSURANCE`, an assumption, [`effectors.js:48`](../frontend/src/sim/effectors.js#L48)). While enough rounds are on their way, the launcher may look for another target.
- **Deconfliction.** One effector per track outside the critical zone, for a free effector being paired and for an engaged one switching target alike; all comers inside it. One approval request per effector at a time. An effector that gave up a task while its rounds may still be flying is credited with a kill they make for 30 s (`RELEASED_FOR`, [`tasking.js:23`](../frontend/src/sim/network/tasking.js#L23)), so the fusion node waits for the sensors instead of cueing another effector at a dead track.

## Kill reports and kill confirmation

SAPIENT has no kill message. When an effector's target dies, the effector reports its task `COMPLETED` with "target destroyed or removed", the fusion node raises a "Kill reported" alert and puts the track on a kill watch, which takes it out of tasking ([`tasking.js:127`](../frontend/src/sim/network/tasking.js#L127)). No effector is offered a track on kill watch, even when the kill was reported earlier in the same tasking pass (`eligible()` refuses it); cameras and jammers leave it out from the next pass. After 2.5 s (`killConfirmDelay`) times the slowest sensor's stretch, the fusion node checks whether any sensor has updated the track since. If none has, it raises "Kill confirmed" and deletes the track; if one has, it warns "Kill NOT confirmed" and the track returns to play ([`fusion.js:79`](../frontend/src/sim/network/fusion.js#L79)). A drone brought down by jamming produces no kill report: its track simply goes quiet and drops.

## Truth and belief

The fusion node works only from reports. The game keeps the truth separately and shows the gap:

- **Truth overlay** (key T): every drone drawn where it really is, in its own paint, its name tag fainter while no sensor has it; each track drawn where the fusion node believes it is, with a ring for its error (and its map symbol if **Map symbols** is ticked), and a line from track to drone when a real drone is within 300 m of the track. A ghost has no line ([`belief-view.js`](../frontend/src/render/belief-view.js)).
- With the overlay off the player sees only the fusion node's picture.

Where the truth is used, and where it is not:

| Used by | Truth or belief |
|---|---|
| Association, track states, classification, threat evaluation, urgency, pairing, camera cueing, jammer switching | belief only |
| Linking a track to a drone (`droneAt`, [`fusion.js:43`](../frontend/src/sim/network/fusion.js#L43)) | truth: the nearest drone within 300 m of the estimate, for the seeker, the overlay and the statistics. It never feeds the fusion node's picture |
| An effector's acceptance (range, line of sight, type) | truth, at the moment the task is sent |
| An accepted engagement | truth: the effector follows the real drone it found, wherever the track goes |
| A shot's chance | the track's error when it was fired lowers the chance by 1 / (1 + (error / 300 m)²) ([`hit-chance.js:38`](../frontend/src/sim/hit-chance.js#L38)) |
| A round whose target dies | re-targets the nearest real drone within 1,500 m of it that the fusion node is tracking (a confirmed or coasting track is linked to it) ([`effectors.js:122`](../frontend/src/sim/effectors.js#L122)) |
| Magazines | read directly by the fusion node |

## Measured performance

### Method

A Node script, [`tools/measure-fusion.js`](../frontend/tools/measure-fusion.js) (`npm run measure` from `frontend/`), plays each run headless, one 0.05 s step at a time, and observes the state after every step without changing it. It stops if a reference scenario does not end on its digest in `frontend/tests/support/reference-digests.json`, so the observed runs are the reference runs. The figures below were measured on 16 November 2026, at game version 0.21.0. Raw tables and digest checks are in `output/vehicles/fusion-measure-021.md` and `fusion-measure-021.log`.

**Scenarios.** The five reference scenarios in [`scenarios.js`](../frontend/tests/support/scenarios.js), set up as `runReferences` sets them up (no resupply between waves), plus the `MIXED` laydown on three more seeds:

| Scenario | Laydown | Seed | Waves |
|---|---|---|---|
| mixed-seed1, mixed-seed7 | MIXED: 1 medium radar, 2 medium RF detectors, 2 medium cameras, 2 medium jammers, 3 interceptor launchers, 1 missile launcher | 1, 7 | 6 |
| mixed-gnss-seed42 | MIXED, with the jammers also jamming satellite navigation | 42 | 4 |
| lasers-seed42 | LASERS: 1 medium radar, 2 small radars, 5 lasers | 42 | 8 |
| jammers-seed1 | JAMMERS: 3 small radars, 6 medium jammers, no other effectors | 1 | 4 |
| mixed-seed2, 3, 4 (not references) | MIXED | 2, 3, 4 | 6 |

All runs: generated terrain seed 1, the "Clear day" conditions, the default attack mix (the four generic types: first-person-view, fixed-wing and fibre-optic strike drones and the fixed-wing spotter), automatic engagement authority, no drawn area. Each measured run took 1 to 5 s of wall time after initial setup, one at a time. The definitions below say exactly what each number counts.

**Definitions.**

- *Detected*: a sensor scan detected the drone at least once (the flight log's first sighting, which `stats.js` also uses), whether or not the report then arrived.
- *Confirmed track*: the first step at which a confirmed or coasting track was linked to the drone by the game's own test, a track estimate within 300 m in 3D (across the ground for a flat track). *Detect to confirm* is that time minus the first detection.
- *First detected by a bearing-only sensor*: the earliest sighting was by an RF detector, camera or acoustic sensor.
- *Median and 90th percentile*: the nearest value in the sorted list, never one worked out between two.
- *Track error*: once per simulated second, on the second, for each confirmed or coasting track linked to a drone, the distance from the estimate to the drone's true position, across the ground and (for tracks with a measured height) in 3D. A track more than 300 m off is not linked, so this error is capped at 300 m by construction; the unlinked time is counted separately below.
- *Error / claimed error*: the error across the ground divided by the track's own `estErr`. Below 1 means the track claims more uncertainty than it has.
- *Track ids per drone*: distinct confirmed tracks linked to one drone over its flight. 1 is one unbroken track; more means breaks, swaps or duplicates.
- *Ghost*: a track that reached confirmed status and was never linked to any drone in any step of its confirmed or coasting life. A link while it was still tentative does not count.
- *Detect to first shot*: the flight log's first shot or beam second at the drone minus its first detection. It includes the time the drone took to fly into reach, so it is not a reaction time.
- *Rounds per round kill*: rounds from guided weapons fired at drones of the type / kills of that type by guided weapons. *Beam seconds per beam kill* likewise. *Shot cost per kill*: everything spent on shots at the type / all kills of the type, including free jamming kills.

### Outcomes

| Scenario | Waves played | Launched | Killed | Leaked or struck | Site health at end | Spent on shots |
| --- | --- | --- | --- | --- | --- | --- |
| mixed-seed1 | 6 | 79 | 54 | 24 | 10 | £1,005,000 |
| mixed-seed7 | 6 | 79 | 69 | 10 | 40 | £1,005,000 |
| mixed-gnss-seed42 | 4 | 40 | 40 | 0 | 100 | £307,500 |
| lasers-seed42 | 8 | 131 | 128 | 0 | 100 | £5,723 |
| jammers-seed1 | 4 (site lost) | 40 | 31 | 6 | 0 | £0 |
| mixed-seed2 | 6 (site lost) | 79 | 57 | 14 | 0 | £555,000 |
| mixed-seed3 | 6 | 79 | 73 | 6 | 100 | £1,455,000 |
| mixed-seed4 | 6 | 79 | 62 | 17 | 10 | £855,000 |

### Tracking, by drone type

MIXED (six runs pooled):

| Drone | Launched | Detected | Confirmed track | First seen, median distance from site | First detected bearing-only | Detect to confirm, median / 90th | Same, first seen by radar, median | Error across the ground, median / 90th | Error in 3D, median | Error / claimed | Track ids per drone |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Fibre-optic | 32 | 88% (28) | 81% (26) | 4,462 m | 7% | 5.1 / 86.4 s | 5.1 s | 21 / 121 m | 36 m | 0.89 | 2.23 |
| First-person-view | 332 | 99% (330) | 88% (291) | 4,921 m | 61% | 21.8 / 109.1 s | 11.0 s | 25 / 116 m | 48 m | 0.81 | 1.71 |
| Fixed-wing strike | 49 | 94% (46) | 82% (40) | 7,512 m | 22% | 10.1 / 79.5 s | 10.1 s | 42 / 133 m | 90 m | 0.67 | 1.77 |
| Fixed-wing spotter | 22 | 100% (22) | 91% (20) | 13,304 m | 82% | 115.2 / 205.1 s | 106.8 s | 54 / 178 m | 116 m | 0.65 | 1.50 |

### Engagement, by drone type

MIXED (six runs pooled):

| Drone | Detect to first shot, median | Killed | by rounds / beam / jamming | Leaked or struck | Left / airborne at the end | Rounds per round kill | Beam seconds per beam kill | Shot cost per kill |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Fibre-optic | 11.3 s | 17 of 32 (53%) | 17 / 0 / 0 | 13 | 0 / 2 | 1.76 | none | £15,221 |
| First-person-view | 27.9 s | 281 of 332 (85%) | 203 / 0 / 78 | 47 | 0 / 4 | 2.34 | none | £7,380 |
| Fixed-wing strike | 49.2 s | 37 of 49 (76%) | 37 / 0 / 0 | 11 | 0 / 1 | 2.86 | none | £58,176 |
| Fixed-wing spotter | 162.1 s | 20 of 22 (91%) | 20 / 0 / 0 | 0 | 0 / 2 | 1.50 | none | £34,875 |

### Laser and jammer reference details

LASERS (lasers-seed42), tracking:

| Drone | Launched | Detected | Confirmed track | First seen, median distance from site | First detected bearing-only | Detect to confirm, median / 90th | Same, first seen by radar, median | Error across the ground, median / 90th | Error in 3D, median | Error / claimed | Track ids per drone |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Fibre-optic | 12 | 100% (12) | 100% (12) | 4,640 m | 0% | 19.1 / 49.1 s | 19.1 s | 53 / 130 m | 101 m | 0.65 | 2.67 |
| First-person-view | 96 | 100% (96) | 100% (96) | 4,666 m | 0% | 14.1 / 86.1 s | 14.1 s | 47 / 133 m | 96 m | 0.71 | 1.69 |
| Fixed-wing strike | 16 | 100% (16) | 100% (16) | 9,820 m | 0% | 8.1 / 87.1 s | 8.1 s | 39 / 140 m | 88 m | 0.67 | 2.88 |
| Fixed-wing spotter | 7 | 100% (7) | 100% (7) | 12,495 m | 0% | 153.1 / 168.1 s | 153.1 s | 50 / 135 m | 103 m | 0.66 | 3.29 |

LASERS (lasers-seed42), engagement:

| Drone | Detect to first shot, median | Killed | by rounds / beam / jamming | Leaked or struck | Left / airborne at the end | Rounds per round kill | Beam seconds per beam kill | Shot cost per kill |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Fibre-optic | 106.0 s | 12 of 12 (100%) | 0 / 12 / 0 | 0 | 0 / 0 | none | 3.3 | £32 |
| First-person-view | 60.0 s | 96 of 96 (100%) | 0 / 96 / 0 | 0 | 0 / 0 | none | 3.8 | £37 |
| Fixed-wing strike | 148.0 s | 16 of 16 (100%) | 0 / 16 / 0 | 0 | 0 / 0 | none | 9.3 | £90 |
| Fixed-wing spotter | 337.0 s | 4 of 7 (57%) | 0 / 4 / 0 | 0 | 3 / 0 | none | 7.8 | £76 |

JAMMERS (jammers-seed1), tracking:

| Drone | Launched | Detected | Confirmed track | First seen, median distance from site | First detected bearing-only | Detect to confirm, median / 90th | Same, first seen by radar, median | Error across the ground, median / 90th | Error in 3D, median | Error / claimed | Track ids per drone |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Fibre-optic | 2 | 50% (1) | 0% (0) | 2,622 m | 0% | none | none | none | none | none | none |
| First-person-view | 32 | 75% (24) | 59% (19) | 2,246 m | 0% | 17.1 / 28.1 s | 17.1 s | 33 / 96 m | 58 m | 0.77 | 1.32 |
| Fixed-wing strike | 4 | 50% (2) | 50% (2) | 4,957 m | 0% | 41.1 / 41.1 s | 41.1 s | 21 / 75 m | 39 m | 0.66 | 1.00 |
| Fixed-wing spotter | 2 | 100% (2) | 100% (2) | 4,566 m | 0% | 44.1 / 44.1 s | 44.1 s | 76 / 172 m | 137 m | 0.84 | 2.50 |

JAMMERS (jammers-seed1), engagement:

| Drone | Detect to first shot, median | Killed | by rounds / beam / jamming | Leaked or struck | Left / airborne at the end | Rounds per round kill | Beam seconds per beam kill | Shot cost per kill |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Fibre-optic | none | 0 of 2 (0%) | 0 / 0 / 0 | 1 | 0 / 1 | none | none | none |
| First-person-view | none | 31 of 32 (97%) | 0 / 0 / 31 | 1 | 0 / 0 | none | none | £0 |
| Fixed-wing strike | none | 0 of 4 (0%) | 0 / 0 / 0 | 4 | 0 / 0 | none | none | none |
| Fixed-wing spotter | none | 0 of 2 (0%) | 0 / 0 / 0 | 0 | 0 / 2 | none | none | none |

### The picture and the tasking, per run

| Scenario | Confirmed tracks | Ghosts | Ghosts with a false alarm among their latest reports | Ghosts with a drone within 300 m across the ground | Confirmed-track time with no drone linked | of which after a drone had been linked | False alarms raised | Engage tasks | at a linked drone | at a dead drone's track (already under kill watch) | at a track that had drifted off its live drone | at a track never linked so far | Rejected: "nothing found" | "Kill NOT confirmed" alerts |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mixed-seed1 | 131 | 22 (17%) | 18 | 4 | 44% | 22% | 1,175 | 292 | 112 | 27 (0) | 56 | 97 | 151 | 9 |
| mixed-seed7 | 146 | 30 (21%) | 23 | 7 | 34% | 24% | 1,244 | 255 | 123 | 31 (0) | 39 | 62 | 112 | 12 |
| mixed-gnss-seed42 | 90 | 20 (22%) | 15 | 5 | 35% | 18% | 749 | 175 | 82 | 10 (0) | 32 | 51 | 77 | 7 |
| lasers-seed42 | 282 | 26 (9%) | 2 | 18 | 16% | 13% | 2,126 | 616 | 611 | 1 (0) | 2 | 2 | 5 | 1 |
| jammers-seed1 | 35 | 3 (9%) | 1 | 2 | 22% | 18% | 1,227 | 0 | 0 | 0 (0) | 0 | 0 | 0 | 0 |
| mixed-seed2 | 132 | 36 (27%) | 26 | 8 | 38% | 17% | 1,184 | 285 | 107 | 22 (0) | 65 | 91 | 156 | 6 |
| mixed-seed3 | 171 | 33 (19%) | 24 | 4 | 28% | 16% | 1,352 | 249 | 109 | 23 (0) | 45 | 72 | 122 | 10 |
| mixed-seed4 | 139 | 45 (32%) | 37 | 12 | 36% | 16% | 1,150 | 282 | 125 | 23 (0) | 41 | 93 | 135 | 5 |

Sensors that fed the ghosts: camera + radar + rf 79; radar + rf 64; radar 38; camera + rf 30; camera + radar 4
Engage tasks: 2,154 sent, 291 lost on the network. Answered: accepted 781; rejected: nothing found at the cued position 758; rejected: no line of sight to target 310; rejected: target outside effector range 14
Accepted tasks ended as: completed: re-tasked 453; completed: target destroyed or removed 213; failed: track lost 60; failed: reloading 39; failed: out of rounds 15; completed: target is leaving 1


### What the numbers say

The six MIXED runs kill 355 of 435 launched drones, compared with 383 in the version-0.20 measurement. Outcomes move in both directions: seed 3 improves from 67 to 73 kills and 40 to 100 site health, while seeds 1 and 7 lose more targets. The shared deterministic event and random-number sequence means a small speed change can move many later engagements. This comparison does not isolate an average real-world effect of speed.

Restoring the old speeds in memory reproduces all five original reference digests. Only the three MIXED reference digests change under the new defaults because those scenarios use STING, now 280/3.6 m/s instead of 80 m/s. Coyote is unchanged; the other corrected missile/interceptor types are absent. The laser and jammer results remain identical. The [speed audit](PROJECTILE_ASSETS_AND_SPEEDS.md) records the cause and qualifications, with raw evidence in `output/vehicles/speed-digest-audit.json`.

Tracking and tasking remain limited. In MIXED, median ground error ranges from 21 to 54 m and 90th-percentile error from 116 to 178 m for linked tracks; badly placed tracks are excluded by the 300 m linking rule. The 3D median ranges from 36 to 116 m. Between 17% and 32% of each MIXED run's confirmed tracks are ghosts. Only 658 of 1,538 MIXED Engage tasks are at a linked drone, and 753 are refused with nothing found at the cue. None of the tasks sent to a dead drone's track are already under kill watch, so the previous same-pass guard still holds.

These are eight runs on one generated terrain in clear conditions, measuring the game against its own truth. They neither certify a real tracker nor calibrate the faster CAMM, AMRAAM, Starstreak or LMM entries, which need separate scenario coverage. No hit chance, damage or inventory was retuned to compensate for the speed correction. The preceding version-0.20 measured section is preserved in `output/vehicles/fusion-measured-020.md`.

## Limits and simplifications

- **Greedy association.** Each report goes to its nearest track on arrival; there is no multiple-hypothesis tracking, joint probabilistic association or track-to-track fusion.
- **One motion model.** Constant velocity with 6 m/s² of process noise. There is no manoeuvre model or switching between models, which a diving or orbiting drone would call for.
- **Bearings as pseudo-measurements.** A bearing is turned into a point on its line with a 4 km error along it, a linearised stand-in for a true angle-only update.
- **No out-of-sequence handling.** A late report is applied at the filter's current time rather than retrodicted.
- **Radar velocity unused.** Radars report Doppler velocity, but the filter takes velocity only from positions.
- **Classification never wrong at source.** A sensor that names a drone names it correctly; errors come only from association. Confidences are not combined.
- **Truth at the effector.** Acceptance and the engagement after it use the real drone; the track only decides whether a drone is within 300 m of the cue.
- **Instant acceptance.** The effector decides to accept or reject when the task is sent, though it acts only when the task arrives. The fusion node also knows at once when a task was lost, rather than waiting for an acknowledgement that never comes.
- **Magazines read directly** by the fusion node, not from status reports.
- **Fixed tasking rhythm.** Tasking runs once a second, so a decision can wait up to 1 s.
- **Assumed rules.** `softKillWait`, `emptyHold`, `FAIR`, `LOOK`, `RELEASED_FOR` and `SALVO_ASSURANCE` are game assumptions, marked as such in the code.

## Where this lives in the code

- [`frontend/src/sim/tracker.js`](../frontend/src/sim/tracker.js): the Kalman filter, association, bearing crossings and track states.
- [`frontend/src/sim/network/sensors.js`](../frontend/src/sim/network/sensors.js): scans, measurement noise, false alarms, classification, camera aiming.
- [`frontend/src/sim/network/fusion.js`](../frontend/src/sim/network/fusion.js): feeding the tracker, refreshing tracks, fused reports, kill confirmation, track alerts.
- [`frontend/src/sim/network/threats.js`](../frontend/src/sim/network/threats.js): the threat library.
- [`frontend/src/sim/network/tasking.js`](../frontend/src/sim/network/tasking.js): urgency, soft kill first, jammer switching, pairing, re-tasking.
- [`frontend/src/sim/network/cameras.js`](../frontend/src/sim/network/cameras.js): camera cueing.
- [`frontend/src/sim/network/authority.js`](../frontend/src/sim/network/authority.js): alerts and engagement authority.
- [`frontend/src/sim/config/world.js`](../frontend/src/sim/config/world.js): `FUSION` and `SENSING` figures.
- [`frontend/src/sim/hit-chance.js`](../frontend/src/sim/hit-chance.js), [`effectors.js`](../frontend/src/sim/effectors.js), [`magazine.js`](../frontend/src/sim/magazine.js): what happens once an effector fires.
- [`frontend/src/sim/stats.js`](../frontend/src/sim/stats.js), [`flight-log.js`](../frontend/src/sim/flight-log.js): the run statistics the game shows, from which some of the measures above are taken.
- [`frontend/src/render/belief-view.js`](../frontend/src/render/belief-view.js): how tracks and the truth overlay are drawn.
