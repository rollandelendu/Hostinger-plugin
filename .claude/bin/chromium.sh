#!/bin/sh
# For tools that take CHROME_PATH: the cloud container's Chromium needs --no-sandbox.
exec /opt/pw-browsers/chromium --no-sandbox "$@"
