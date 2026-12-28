#!/bin/sh
# Replace system() so no service or sensor is started.
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT HUP INT TERM
cat > "$tmp/mock.c" <<'MOCK'
#include <stdio.h>
#include <stdlib.h>
int __wrap_system(const char *command)
{
    static int calls;
    printf("mock-command:%s\n", command);
    ++calls;
    if (calls == atoi(getenv("FAIL_AT")))
        return atoi(getenv("FAIL_STATUS"));
    return 0;
}
MOCK
${CC:-cc} -Wall -Wextra -Werror launcher.c "$tmp/mock.c" -Wl,--wrap=system -o "$tmp/launcher"
FAIL_AT=0 FAIL_STATUS=0 "$tmp/launcher" >"$tmp/log" 2>&1
test "$(grep -c '^mock-command:' "$tmp/log")" -eq 3
for fail_at in 1 2 3; do
    for fail_status in -1 256 32512 15; do
        if FAIL_AT=$fail_at FAIL_STATUS=$fail_status "$tmp/launcher" >"$tmp/log" 2>&1; then
            echo 'Expected nonzero exit status' >&2
            exit 1
        fi
        test "$(grep -c '^mock-command:' "$tmp/log")" -eq "$fail_at"
    done
done
printf 'Launcher tests passed.\n'
