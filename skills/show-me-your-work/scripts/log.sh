#!/usr/bin/env bash
# Append a well-formed row to a show-me-your-work decision log (TSV).
# Single-writer Unix/Git Bash helper; use scripts/log.py for parallel writers.
# Usage: log.sh <logfile> <phase> <decision> <why> <evidence> <result>
set -euo pipefail

script_dir="$(dirname -- "$0")"
if [ -f "$script_dir/log.py" ]; then
	if command -v python3 >/dev/null 2>&1; then
		exec python3 "$script_dir/log.py" "$@"
	elif command -v python >/dev/null 2>&1; then
		exec python "$script_dir/log.py" "$@"
	fi
fi

if [ "$#" -ne 6 ]; then
	printf 'usage: log.sh <logfile> <phase> <decision> <why> <evidence> <result>\n' >&2
	exit 1
fi

logfile="$1"
shift

logdir="$(dirname -- "$logfile")"
if [ -n "$logdir" ] && [ "$logdir" != "." ] && [ ! -d "$logdir" ]; then
	mkdir -p "$logdir"
fi

prefix=""
if [ ! -s "$logfile" ]; then
	prefix=$'ts\tphase\tdecision\twhy\tevidence\tresult\n'
elif [ "$(tail -c 1 -- "$logfile" | wc -l)" -eq 0 ]; then
	prefix=$'\n'
fi

ts="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
clean() {
	local v trimmed
	v=$(printf '%s' "$1" | tr '\000\t\n\r\013\014\034\035\036' '         ')
	trimmed="${v#"${v%%[![:space:]]*}"}"
	case "$trimmed" in
		=*|+*|-*|@*|\"*) printf "'%s" "$v" ;;
		*) printf '%s' "$v" ;;
	esac
}
printf -v row '%s%s\t%s\t%s\t%s\t%s\t%s\n' \
	"$prefix" "$ts" "$(clean "$1")" "$(clean "$2")" "$(clean "$3")" "$(clean "$4")" "$(clean "$5")"
if [ "$(perl -e 'print "ok"' 2>/dev/null </dev/null)" = ok ]; then
	printf '%s' "$row" |
		perl -e 'binmode STDIN; binmode STDOUT; local $/; $_ = <STDIN>;
			my $n = syswrite(STDOUT, $_) // die "log.sh: $!\n";
			$n == length or die "log.sh: short write, appended $n of ", length, " bytes of the row\n"' \
			>> "$logfile"
else
	printf '%s' "$row" >> "$logfile"
fi
