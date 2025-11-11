#!/usr/bin/env python3
import argparse
import concurrent.futures
import json
import os
import sys
import time
from datetime import datetime, timezone

import psycopg2
from psycopg2 import OperationalError


def now_iso():
	# Millisecond precision UTC for cross-system correlation
	return datetime.now(timezone.utc).astimezone().isoformat(timespec="milliseconds")


def attempt_connection(host, port, dbname, user, password, app_name, timeout_s):
	start_ts = time.time()
	start_iso = now_iso()
	ok = False
	error = None
	try:
		conn = psycopg2.connect(
			host=host,
			port=port,
			dbname=dbname,
			user=user,
			password=password,
			connect_timeout=max(1, int(timeout_s)),
			options=f"-c application_name={app_name}",
		)
		# If we connect, immediately close; in spoofing this should not happen
		conn.close()
		ok = True
	except OperationalError as e:
		error = str(e).strip().replace("\n", " | ")
	except Exception as e:
		error = f"unexpected: {type(e).__name__}: {e}"
	end_ts = time.time()
	end_iso = now_iso()
	latency_ms = int((end_ts - start_ts) * 1000)
	return {
		"t_start": start_iso,
		"t_end": end_iso,
		"latency_ms": latency_ms,
		"ok": ok,
		"error": error,
	}


def worker(args):
	return attempt_connection(**args)


def main():
	parser = argparse.ArgumentParser(description="ASR2 attacker simulator for PostgreSQL/RDS.")
	parser.add_argument("--host", default=os.getenv("DB_HOST"), required=False)
	parser.add_argument("--port", type=int, default=int(os.getenv("DB_PORT", "5432")))
	parser.add_argument("--dbname", default=os.getenv("DB_NAME", "postgres"))
	parser.add_argument("--user", default=os.getenv("DB_USER"))
	parser.add_argument("--password", default=os.getenv("DB_PASSWORD"))
	parser.add_argument("--attempts", type=int, default=int(os.getenv("ATTEMPTS", "100")))
	parser.add_argument("--concurrency", type=int, default=int(os.getenv("CONCURRENCY", "10")))
	parser.add_argument("--timeout", type=int, default=int(os.getenv("CONNECT_TIMEOUT", "3")))
	parser.add_argument("--app-name", default=os.getenv("APP_NAME", "asr2-attacker"))
	parser.add_argument("--scenario", choices=["fake_creds", "valid_but_unauthorized"], default=os.getenv("SCENARIO", "fake_creds"))
	args = parser.parse_args()

	if not args.host:
		print("ERROR: DB_HOST is required", file=sys.stderr)
		sys.exit(2)
	if not args.user:
		print("ERROR: DB_USER is required", file=sys.stderr)
		sys.exit(2)

	# Scenario control: in fake_creds we ensure password is bogus unless provided
	if args.scenario == "fake_creds" and not args.password:
		args.password = "definitely-wrong-password"

	task_proto = dict(
		host=args.host,
		port=args.port,
		dbname=args.dbname,
		user=args.user,
		password=args.password,
		app_name=args.app_name,
		timeout_s=args.timeout,
	)

	results = []
	start_batch = now_iso()
	with concurrent.futures.ThreadPoolExecutor(max_workers=args.concurrency) as executor:
		futures = [executor.submit(worker, task_proto) for _ in range(args.attempts)]
		for fut in concurrent.futures.as_completed(futures):
			results.append(fut.result())
	end_batch = now_iso()

	# Aggregate metrics
	total = len(results)
	success = sum(1 for r in results if r["ok"])
	failures = total - success
	avg_latency = int(sum(r["latency_ms"] for r in results) / max(1, total))

	summary = {
		"experiment": "ASR2-confidentialidad",
		"scenario": args.scenario,
		"t_start": start_batch,
		"t_end": end_batch,
		"attempts": total,
		"success_connections": success,
		"blocked_connections": failures,
		"blocked_rate": round(failures / max(1, total), 4),
		"avg_latency_ms": avg_latency,
	}

	print(json.dumps({"type": "summary", "data": summary}))
	for r in results:
		print(json.dumps({"type": "attempt", "data": r}))


if __name__ == "__main__":
	main()


