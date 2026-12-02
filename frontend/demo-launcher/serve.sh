#!/bin/sh
# Mac and Linux: serves this folder on this computer only, and opens it. Needs python3. Ctrl+C stops it.
cd "$(dirname "$0")" || exit 1
PORT=8765
( sleep 1; (command -v open >/dev/null && open "http://localhost:$PORT/") || (command -v xdg-open >/dev/null && xdg-open "http://localhost:$PORT/") ) &
echo "Bombadil demo is running at http://localhost:$PORT/"
exec python3 -m http.server "$PORT" --bind 127.0.0.1
