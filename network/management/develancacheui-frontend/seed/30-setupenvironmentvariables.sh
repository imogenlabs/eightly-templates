#!/bin/sh
cat > /usr/share/nginx/html/environment.js <<EOF
window.ENV = {
  "BACKENDURL": "$BACKENDURL"
}
EOF
