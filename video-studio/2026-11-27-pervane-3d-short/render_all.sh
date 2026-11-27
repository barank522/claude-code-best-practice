#!/bin/bash
# Renders hook, panel and cutaway frames for each style into frames_<style>/ using 4 parallel workers.
cd "$(dirname "$0")"
jobs_for() { local st=$1 o=frames_$1
  echo "hook 0 119 $o/hook"; for r in "119 391" "392 664" "665 937" "938 1211"; do echo "panel $r $o/panel"; done
  for k in 0 1 2 3 4 5 6 7; do s=$((150+150*k)); echo "cut $s $((s+41)) $o/cut"; done; }
for st in "$@"; do jobs_for $st | sed "s/^/$st /"; done | xargs -P 4 -L 1 sh -c 'STYLE=$0 node render.cjs $1 $2 $3 $4 >/dev/null 2>>render_err.log || echo "FAIL $0 $1 $2" >> render_err.log'
for st in "$@"; do echo "$st hook=$(ls frames_$st/hook | wc -l) panel=$(ls frames_$st/panel | wc -l) cut=$(ls frames_$st/cut | wc -l)"; done
