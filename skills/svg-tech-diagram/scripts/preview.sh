#!/bin/sh
set -eu

if [ "$#" -ne 1 ] || [ ! -f "$1" ]; then
    printf '%s\n' '用法  sh preview.sh <图文件.svg>' >&2
    exit 2
fi

xmllint --nonet --noout - < "$1"
preview_dir=$(mktemp -d "${TMPDIR:-/tmp}/svg-tech-diagram.XXXXXXXX")
rsvg-convert -o "$preview_dir/full.png" < "$1"
rsvg-convert -w 700 -o "$preview_dir/column.png" < "$1"
printf '%s\n' "$preview_dir/full.png" "$preview_dir/column.png"
