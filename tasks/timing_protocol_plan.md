# Timing + Sparkle↔CoreS3 protocol plan (agreed 2026-10-27; parked, resume here)

## Decisions
- Order: A → D (bench) → B → D → C → D. Never call timing "fixed" before its bench measurement.
- Protocol: **compact text lines**, not JSON (e.g. `T 105`, `L kpanlogo 32` + raw piece lines, `S pos,bar,play,spd,bat`).
- Unavoidable stall: **catch up** (skip, tempo stays true) **plus instrumentation** (log the worst pass gap and skipped strokes).

## A. Sparkle timing (test-first)
1. Every pass, the critical path runs and is never skipped: advance the clock, collect beats, write the pods, start or stop the click.
2. Optional work is gated on slack. The player reports the ms until the next stroke, and each optional task (dial read, OLED refresh, settings save, UART parse, `gc.collect()`) runs only if the slack exceeds its measured cost.
3. I2C at 400 kHz, falling back to 100 kHz. The OLED redraws only the changed line; if the bus is stuck at 100 kHz, it updates only while paused.
4. Instrumentation: worst pass gap and skipped strokes, on the OLED/serial.

## B. Protocol (spec first, then Sparkle code with a fake UART)
- The Sparkle owns all state. The CoreS3 sends requests; the Sparkle broadcasts state with a sequence number.
- Piece loads apply at the next bar start or while paused, never mid-bar.
- Handshake: hello → full snapshot → heartbeat. The Sparkle always runs standalone.
- UART receive buffer 4096. A piece streams line by line with an ack per line, reusing the piece-file format; each line carries a length/checksum and bad lines are dropped and resent.
- Tests:
  - 300 ms stall
  - mid-bar load
  - buffer overflow
  - tempo changed on both boards at once
  - broken line

## C. Minimal CoreS3 program: handshake, state display, tempo/play/piece requests. The editor comes later.
## D. Bench (NordVPN paused): loop Hz, worst gap, OLED refresh ms, current draw.
