#!/usr/bin/env bash
set -euo pipefail

# Simple orchestrator for ASR2 spoofing experiment attempts.
# Requires: python3, psycopg2-binary, jq (optional for pretty output)

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="${SCRIPT_DIR}/out"
mkdir -p "${LOG_DIR}"

# Common env (override as needed)
: "${DB_HOST:?DB_HOST is required}"
: "${DB_PORT:=5432}"
: "${DB_NAME:=postgres}"
: "${DB_USER:?DB_USER is required}"
: "${DB_PASSWORD:=}" # optional in fake_creds
: "${ATTEMPTS:=200}"
: "${CONCURRENCY:=20}"
: "${CONNECT_TIMEOUT:=3}"
: "${APP_NAME:=asr2-attacker}"

run_scenario() {
	local scenario="$1"
	local ts; ts="$(date -Iseconds)"
	local outfile="${LOG_DIR}/results_${scenario}_$(date +%s).jsonl"
	echo "Running scenario=${scenario} -> ${outfile}"
	(
		export DB_HOST DB_PORT DB_NAME DB_USER DB_PASSWORD ATTEMPTS CONCURRENCY CONNECT_TIMEOUT APP_NAME SCENARIO="${scenario}"
		python3 "${SCRIPT_DIR}/attacker.py"
	) | tee "${outfile}"
	echo "Done scenario=${scenario}"
}

run_scenario fake_creds
# For valid_but_unauthorized, provide a real user without role/perm or blocked by pg_hba/IAM
# export DB_USER="valid_user_without_perms"
# export DB_PASSWORD="valid_but_unauthorized_password"
# run_scenario valid_but_unauthorized

echo "Finished. See ${LOG_DIR}/ for artifacts."


