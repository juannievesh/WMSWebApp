#!/usr/bin/env python3
import argparse
import json
import sys
from statistics import mean


def parse_stream(stream):
	summaries = []
	attempts = []
	for line in stream:
		line = line.strip()
		if not line:
			continue
		try:
			obj = json.loads(line)
		except Exception:
			# Skip non-JSON lines
			continue
		if obj.get("type") == "summary":
			summaries.append(obj["data"])
		elif obj.get("type") == "attempt":
			attempts.append(obj["data"])
	return summaries, attempts


def aggregate(attempts):
	total = len(attempts)
	success = sum(1 for a in attempts if a.get("ok"))
	failures = total - success
	latencies = [a.get("latency_ms", 0) for a in attempts]
	avg_latency = int(mean(latencies)) if latencies else 0
	return {
		"attempts": total,
		"success_connections": success,
		"blocked_connections": failures,
		"blocked_rate": round(failures / max(1, total), 4),
		"avg_latency_ms": avg_latency,
	}


def main():
	parser = argparse.ArgumentParser(description="Parse ASR2 attacker output (jsonl) and compute metrics.")
	parser.add_argument("files", nargs="*", help="One or more jsonl files produced by attacker.py")
	args = parser.parse_args()

	all_summaries = []
	all_attempts = []
	if not args.files:
		summaries, attempts = parse_stream(sys.stdin)
		all_summaries.extend(summaries)
		all_attempts.extend(attempts)
	else:
		for path in args.files:
			with open(path, "r", encoding="utf-8") as fh:
				summaries, attempts = parse_stream(fh)
				all_summaries.extend(summaries)
				all_attempts.extend(attempts)

	agg = aggregate(all_attempts)
	out = {"computed": agg, "reported_summaries": all_summaries}
	print(json.dumps(out, indent=2))


if __name__ == "__main__":
	main()


