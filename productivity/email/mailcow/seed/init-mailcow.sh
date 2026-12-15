#!/bin/sh
set -e

DATA_DIR="${MAILCOW_DATA_DIR:-/mailcow-data}"
CN_HOST="${MAILCOW_HOSTNAME:-mail.localhost}"

mkdir -p "$DATA_DIR"

if [ ! -f "$DATA_DIR/.mailcow-initialized" ]; then
  if command -v apk >/dev/null 2>&1; then
    apk add --no-cache curl tar gzip openssl
  fi
  curl -fsSL -o /tmp/mailcow-master.tar.gz \
    https://github.com/mailcow/mailcow-dockerized/archive/refs/heads/master.tar.gz
  tar -xzf /tmp/mailcow-master.tar.gz --no-same-owner --strip-components=2 \
    -C "$DATA_DIR" mailcow-dockerized-master/data
  rm -f /tmp/mailcow-master.tar.gz
  rm -rf "$DATA_DIR/Dockerfiles"
  touch "$DATA_DIR/.mailcow-initialized"
fi

mkdir -p \
  "$DATA_DIR/assets/ssl" \
  "$DATA_DIR/assets/ssl-example" \
  "$DATA_DIR/web/.well-known/acme-challenge" \
  "$DATA_DIR/mailcowauth" \
  "$DATA_DIR/hooks/phpfpm" \
  "$DATA_DIR/hooks/sogo" \
  "$DATA_DIR/hooks/rspamd" \
  "$DATA_DIR/hooks/unbound" \
  "$DATA_DIR/hooks/dovecot" \
  "$DATA_DIR/hooks/postfix"

if [ ! -f "$DATA_DIR/conf/rspamd/override.d/worker-controller-password.inc" ]; then
  echo '# Placeholder' > "$DATA_DIR/conf/rspamd/override.d/worker-controller-password.inc"
fi

if [ ! -f "$DATA_DIR/assets/ssl/cert.pem" ] || [ ! -f "$DATA_DIR/assets/ssl/key.pem" ]; then
  if ! command -v openssl >/dev/null 2>&1 && command -v apk >/dev/null 2>&1; then
    apk add --no-cache openssl
  fi
  openssl req -x509 -newkey rsa:2048 \
    -keyout "$DATA_DIR/assets/ssl-example/key.pem" \
    -out "$DATA_DIR/assets/ssl-example/cert.pem" \
    -days 365 \
    -subj "/C=DE/ST=NRW/L=Willich/O=mailcow/OU=mailcow/CN=${CN_HOST}" \
    -sha256 -nodes
  for f in cert.pem key.pem dhparams.pem; do
    if [ ! -f "$DATA_DIR/assets/ssl/$f" ] && [ -f "$DATA_DIR/assets/ssl-example/$f" ]; then
      cp "$DATA_DIR/assets/ssl-example/$f" "$DATA_DIR/assets/ssl/$f"
    fi
  done
fi

if [ ! -f "$DATA_DIR/web/inc/app_info.inc.php" ]; then
  NOW_TS=$(date +%s)
  cat <<EOF > "$DATA_DIR/web/inc/app_info.inc.php"
<?php
  \$MAILCOW_GIT_VERSION="master";
  \$MAILCOW_LAST_GIT_VERSION="";
  \$MAILCOW_GIT_OWNER="mailcow";
  \$MAILCOW_GIT_REPO="mailcow-dockerized";
  \$MAILCOW_GIT_URL="https://github.com/mailcow/mailcow-dockerized";
  \$MAILCOW_GIT_COMMIT="";
  \$MAILCOW_GIT_COMMIT_DATE="";
  \$MAILCOW_BRANCH="master";
  \$MAILCOW_UPDATEDAT=${NOW_TS};
?>
EOF
fi

if [ ! -f "$DATA_DIR/web/inc/vars.local.inc.php" ]; then
  cat <<'EOF' > "$DATA_DIR/web/inc/vars.local.inc.php"
<?php
$default_pass_scheme = 'BLF-CRYPT';
EOF
fi

if grep -q 'if (fsockopen("tcp://dockerapi", 443' "$DATA_DIR/web/inc/prerequisites.inc.php"; then
  sed -i 's#if (fsockopen("tcp://dockerapi", 443#if (getenv("SKIP_DOCKERAPI") !== "y" \&\& @fsockopen("tcp://dockerapi", 443#' \
    "$DATA_DIR/web/inc/prerequisites.inc.php"
fi

if ! grep -q 'SKIP_DOCKERAPI' "$DATA_DIR/web/inc/functions.docker.inc.php"; then
  sed -i 's#global \$DOCKER_TIMEOUT;#if (getenv("SKIP_DOCKERAPI") === "y") { return ($action === "info" || $action === "containers") ? array() : false; } global $DOCKER_TIMEOUT;#' \
    "$DATA_DIR/web/inc/functions.docker.inc.php"
fi

cat <<'EOF' > "$DATA_DIR/conf/phpfpm/entrypoint.sh"
#!/bin/bash
set -e
if [[ "${SKIP_DOCKERAPI:-y}" =~ ^([yY][eE][sS]|[yY])+$ ]]; then
  awk '
    /^# Check mysql_upgrade/ { skip=1; next }
    /^if \[\[ "\$\{MASTER\}"/ { skip=0 }
    !skip { print }
  ' /docker-entrypoint.sh > /tmp/docker-entrypoint-no-dockerapi.sh
  chmod 755 /tmp/docker-entrypoint-no-dockerapi.sh
  exec /tmp/docker-entrypoint-no-dockerapi.sh "$@"
fi
exec /docker-entrypoint.sh "$@"
EOF

cp -f "$DATA_DIR/conf/dovecot/auth/mailcowauth.php" "$DATA_DIR/mailcowauth/mailcowauth.php"
for f in functions.inc.php functions.auth.inc.php sessions.inc.php functions.mailbox.inc.php functions.ratelimit.inc.php functions.acl.inc.php; do
  cp -f "$DATA_DIR/web/inc/$f" "$DATA_DIR/mailcowauth/$f"
done

cat <<'EOF' > "$DATA_DIR/hooks/phpfpm/10-copy-php-conf.sh"
#!/bin/sh
cp -f /mailcow-phpfpm-conf/php-fpm.d/pools.conf /usr/local/etc/php-fpm.d/z-pools.conf
cp -f /mailcow-phpfpm-conf/php-conf.d/opcache-recommended.ini /usr/local/etc/php/conf.d/opcache-recommended.ini
cp -f /mailcow-phpfpm-conf/php-conf.d/upload.ini /usr/local/etc/php/conf.d/upload.ini
cp -f /mailcow-phpfpm-conf/php-conf.d/other.ini /usr/local/etc/php/conf.d/zzz-other.ini
EOF

cat <<'EOF' > "$DATA_DIR/hooks/sogo/10-copy-branding.sh"
#!/bin/sh
[ -f /etc/sogo/custom-favicon.ico ] && cp -f /etc/sogo/custom-favicon.ico /usr/local/lib/GNUstep/SOGo/WebServerResources/img/sogo.ico
[ -f /etc/sogo/custom-shortlogo.svg ] && cp -f /etc/sogo/custom-shortlogo.svg /usr/local/lib/GNUstep/SOGo/WebServerResources/img/sogo-compact.svg
[ -f /etc/sogo/custom-fulllogo.svg ] && cp -f /etc/sogo/custom-fulllogo.svg /usr/local/lib/GNUstep/SOGo/WebServerResources/img/sogo-full.svg
[ -f /etc/sogo/custom-fulllogo.png ] && cp -f /etc/sogo/custom-fulllogo.png /usr/local/lib/GNUstep/SOGo/WebServerResources/img/sogo-logo.png
[ -f /etc/sogo/custom-theme.js ] && cp -f /etc/sogo/custom-theme.js /usr/local/lib/GNUstep/SOGo/WebServerResources/js/theme.js
[ -f /etc/sogo/custom-sogo.js ] && cp -f /etc/sogo/custom-sogo.js /usr/local/lib/GNUstep/SOGo/WebServerResources/js/custom-sogo.js
exit 0
EOF

cat <<'EOF' > "$DATA_DIR/hooks/rspamd/10-copy-rspamd-conf.sh"
#!/bin/sh
cp -f /mailcow-rspamd-conf/rspamd.conf.local /etc/rspamd/rspamd.conf.local
cp -f /mailcow-rspamd-conf/rspamd.conf.override /etc/rspamd/rspamd.conf.override
chown _rspamd:_rspamd /etc/rspamd/rspamd.conf.local /etc/rspamd/rspamd.conf.override
EOF

cat <<'EOF' > "$DATA_DIR/hooks/unbound/10-fix-perms.sh"
#!/bin/sh
chown -R root:unbound /etc/unbound
chmod 775 /etc/unbound
[ -f /etc/unbound/trusted-key.key ] && chmod 664 /etc/unbound/trusted-key.key
exit 0
EOF

chmod 755 \
  "$DATA_DIR/conf/phpfpm/entrypoint.sh" \
  "$DATA_DIR/hooks/phpfpm/10-copy-php-conf.sh" \
  "$DATA_DIR/hooks/sogo/10-copy-branding.sh" \
  "$DATA_DIR/hooks/rspamd/10-copy-rspamd-conf.sh" \
  "$DATA_DIR/hooks/unbound/10-fix-perms.sh"

find "$DATA_DIR/web" "$DATA_DIR/mailcowauth" "$DATA_DIR/assets/ssl" -type d -exec chmod 755 {} +
find "$DATA_DIR/web" "$DATA_DIR/mailcowauth" "$DATA_DIR/assets/ssl" -type f -exec chmod 644 {} +

echo "mailcow-init completed successfully"
