#!/bin/sh
cd "$(dirname "$0")" || exit 1
node baseplate-check.mjs
result=$?
printf '\nPress Enter to finish.'
read -r answer
exit "$result"
