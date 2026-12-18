#!/bin/bash
# SPDX-License-Identifier: AGPL-3.0-only
set -euo pipefail

case "$1" in
    smoke)
        printf '<h1>Installer smoke</h1>\n' > "$HOME/page.html"
        extracted=$("$2" get h1 "$HOME/page.html")
        test "$extracted" = '"Installer smoke"'
        ;;
    macos-compatibility)
        :
        ;;
    *)
        printf 'Unknown product installer fixture: %s\n' "$1" >&2
        exit 2
        ;;
esac
