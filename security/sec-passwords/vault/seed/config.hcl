# config.hcl -- installed by Eight.ly OS.
#
# Eight.ly OS creates this file for you on first install. Docker creates a
# DIRECTORY at any bind-mount path that does not exist, and Vault then exits
# immediately because it has no configuration to load. This file is written
# once and is NEVER overwritten by an update, a redeploy or a container
# restart -- anything you change here is kept.
#
# To edit it: change /opt/appdata/vault/config.hcl on the host and restart the
# container.
#
# This is a single-node file-storage Vault, which is what the appliance can
# offer out of the box. It starts SEALED, which is normal: open the UI on port
# 8200 and run the initialise/unseal flow to get your unseal keys and root
# token. Keep those somewhere off this machine.
#
# TLS is disabled here because Traefik terminates HTTPS in front of the
# container. If you ever expose port 8200 directly, add a tls_cert_file and
# tls_key_file to the listener below.
#
# Reference: https://developer.hashicorp.com/vault/docs/configuration

ui = true

listener "tcp" {
  address     = "0.0.0.0:8200"
  tls_disable = true
}

storage "file" {
  path = "/vault/file"
}

api_addr = "http://0.0.0.0:8200"

# The container does not hold the IPC_LOCK capability, so Vault must not try to
# mlock its memory. Leave this true unless you add cap_add: IPC_LOCK.
disable_mlock = true
