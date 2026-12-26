"""AeroDock JSONL telemetry simulator and validator."""
import argparse
import json
import sys
import time


def classify(mm, previous):
    if mm is None:
        return "unknown"
    if mm <= 100 or (previous == "near" and mm <= 120):
        return "near"
    if mm <= 500 or (previous == "approach" and mm <= 520):
        return "approach"
    return "far"


def simulate(count):
    state = "unknown"
    for seq in range(count):
        mm = max(50, 1000 - (seq % 96) * 10)
        state = classify(mm, state)
        yield dict(seq=seq, t_ms=seq * 20, valid=True, distance_mm=mm, state=state)


def validate(row):
    if not isinstance(row, dict):
        raise ValueError("expected a JSON object")
    for field in ("seq", "t_ms"):
        if type(row.get(field)) is not int or not 0 <= row[field] <= 0xffffffff:
            raise ValueError(f"invalid {field}")
    if type(row.get("valid")) is not bool:
        raise ValueError("invalid valid flag")
    mm = row.get("distance_mm")
    if row["valid"] and (type(mm) is not int or not 0 <= mm <= 65535):
        raise ValueError("invalid distance_mm")
    if not row["valid"] and mm is not None:
        raise ValueError("invalid sample must use null distance")
    if row.get("state") not in ("unknown", "far", "approach", "near"):
        raise ValueError("invalid state")
    if not row["valid"] and row["state"] != "unknown":
        raise ValueError("invalid sample must have unknown state")
    return row


def main():
    parser = argparse.ArgumentParser()
    subs = parser.add_subparsers(dest="command", required=True)
    sim = subs.add_parser("simulate")
    sim.add_argument("--count", type=int, default=100)
    subs.add_parser("check")
    serial = subs.add_parser("serial")
    serial.add_argument("--port", required=True)
    serial.add_argument("--baud", type=int, default=115200)
    args = parser.parse_args()
    if args.command == "simulate":
        if args.count < 0:
            parser.error("count must be nonnegative")
        for row in simulate(args.count):
            print(json.dumps(row, separators=(",", ":")))
        return
    if args.command == "serial":
        try:
            import serial
        except ImportError:
            parser.error("serial mode requires pyserial (pip install pyserial)")
        with serial.Serial(args.port, args.baud, timeout=1) as port:
            try:
                while True:
                    line = port.readline()
                    if line:
                        try:
                            print(json.dumps(validate(json.loads(line))), flush=True)
                        except (ValueError, UnicodeError) as exc:
                            print(f"invalid serial line: {exc}", file=sys.stderr)
            except KeyboardInterrupt:
                return
    else:
        count = bad = gaps = 0
        previous = None
        for line in sys.stdin:
            try:
                row = validate(json.loads(line))
            except (ValueError, UnicodeError) as exc:
                bad += 1
                print(f"invalid line: {exc}", file=sys.stderr)
                continue
            if previous is not None and row["seq"] != ((previous + 1) & 0xffffffff):
                gaps += 1
            previous = row["seq"]
            count += 1
        print(f"valid={count} invalid={bad} sequence_discontinuities={gaps}")
        if bad or gaps or not count:
            sys.exit(1)


if __name__ == "__main__":
    main()
