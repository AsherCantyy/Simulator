---
run_id: HIL-YYYYMMDD-01
date_utc: 2026-12-27
operator: TBD
commit_sha: TBD
firmware_sha256: TBD
hardware_rev: TBD
result: PENDING
artifacts_dir: docs/hil/runs/HIL-YYYYMMDD-01/artifacts
---

# HIL Bench Verification Checklist -- HIL-YYYYMMDD-01

Copy this template to `docs/hil/runs/HIL-YYYYMMDD-NN.md`, replace all `TBD` fields with verified bench data, attach raw evidence under `artifacts_dir`, and set `result: PASS` only after every required check passes.

## Pre-Power Safety Checks

| Check | Expected | Observed | Status |
| --- | --- | --- | --- |
| E-stop reachable and functional | Cuts actuator power immediately | TBD | PENDING |
| Bench supply current limit set | Matches target board safe limit | TBD | PENDING |
| Electrical and ground isolation | No unintended shorts or ground loops | TBD | PENDING |

## Power-Up & Boot

| Check | Expected | Observed | Status |
| --- | --- | --- | --- |
| Supply rails within tolerance | 3.3 V / actuator rails nominal | TBD | PENDING |
| Firmware banner and version log | Matches `commit_sha` over UART | TBD | PENDING |
| Reset and brownout recovery | Clean deterministic restart | TBD | PENDING |

## Sensor/Actuator Sanity

| Check | Expected | Observed | Status |
| --- | --- | --- | --- |
| MEMS / IMU readings at rest | Plausible bias and orientation | TBD | PENDING |
| Servo / gimbal travel limits | Stays within mechanical stops | TBD | PENDING |
| Control loop timing / jitter | Within specified deadline margin | TBD | PENDING |

## Fault-Injection & Watchdog Checks

| Check | Expected | Observed | Status |
| --- | --- | --- | --- |
| Watchdog starvation test | MCU resets cleanly to safe state | TBD | PENDING |
| Sensor disconnect / timeout | Enters faulted safe output state | TBD | PENDING |
| Power-loss / E-stop recovery | No unintended motion on re-enable | TBD | PENDING |

## Artifact Capture Manifest

| Artifact | Path / Link | SHA-256 / Notes |
| --- | --- | --- |
| Firmware image (`.elf`/`.bin`) | TBD | Must match `firmware_sha256` |
| Linker map file (`.map`) | TBD | From Stage 4 build artifact |
| Raw UART console log | TBD | Boot + test transcript |
| Oscilloscope / logic captures | TBD | PWM, bus, or fault waveforms |
| Bench notes / media | TBD | Optional setup photos/videos |

## Human Sign-Off

- Operator: TBD
- Date (UTC): TBD
- Final Result: PENDING (`PASS` or `FAIL` required before closing run)
- Notes / Follow-up Issues: None
