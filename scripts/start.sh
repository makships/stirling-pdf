#!/usr/bin/env bash
# Start Docker (if needed), Portainer, and Stirling PDF.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

need_sudo() {
  if docker info >/dev/null 2>&1; then
    DOCKER=(docker)
  else
    DOCKER=(sudo docker)
  fi
}

start_docker() {
  if docker info >/dev/null 2>&1 || sudo docker info >/dev/null 2>&1; then
    return 0
  fi
  if ! pgrep -x containerd >/dev/null; then
    sudo containerd >/tmp/containerd.log 2>&1 &
    sleep 1
  fi
  if ! pgrep -x dockerd >/dev/null; then
    sudo dockerd >/tmp/dockerd.log 2>&1 &
  fi
  for _ in $(seq 1 30); do
    if sudo docker info >/dev/null 2>&1; then
      return 0
    fi
    sleep 1
  done
  echo "Docker did not start. Check /tmp/dockerd.log" >&2
  exit 1
}

ensure_secrets() {
  mkdir -p "$ROOT/.secrets" "$ROOT/stirling-data"/{configs,logs,customFiles,pipeline,storage,tessdata}
  chmod 700 "$ROOT/.secrets"
  if [[ ! -f "$ROOT/.secrets/portainer_admin_password.txt" ]]; then
    openssl rand -base64 18 | tr -d '/+=\n' | cut -c1-16 | awk '{print $0 "Aa1"}' > "$ROOT/.secrets/portainer_admin_password.txt"
  fi
  chmod 600 "$ROOT/.secrets/"*
}

# Portainer builds published-port links from this host. localhost matches a
# forwarded port on the computer that opens the Docker UI.
set_portainer_public_url() {
  local password token
  password="$(tr -d '\n' < "$ROOT/.secrets/portainer_admin_password.txt")"
  for _ in $(seq 1 30); do
    if curl -sf -m 2 http://127.0.0.1:19000/api/system/status >/dev/null; then
      break
    fi
    sleep 1
  done
  token="$(
    curl -sf -m 8 -X POST http://127.0.0.1:19000/api/auth \
      -H 'Content-Type: application/json' \
      --data-binary "{\"Username\":\"admin\",\"Password\":\"${password}\"}" \
      | python3 -c 'import json,sys; print(json.load(sys.stdin)["jwt"])'
  )"
  curl -sf -m 8 -X PUT http://127.0.0.1:19000/api/endpoints/1 \
    -H "Authorization: Bearer ${token}" \
    -H 'Content-Type: application/json' \
    --data-binary '{"Name":"local","URL":"unix:///var/run/docker.sock","PublicURL":"localhost","GroupID":1,"TLS":false,"TLSSkipVerify":false,"TLSSkipClientVerify":false}' \
    >/dev/null
}

start_docker
need_sudo
ensure_secrets

"${DOCKER[@]}" compose -f "$ROOT/portainer-compose.yml" up -d
set_portainer_public_url

if ! "${DOCKER[@]}" inspect stirling-pdf >/dev/null 2>&1; then
  "${DOCKER[@]}" compose -f "$ROOT/docker-compose.yml" up -d
elif [[ "$("${DOCKER[@]}" inspect stirling-pdf --format '{{.State.Running}}')" != "true" ]]; then
  "${DOCKER[@]}" start stirling-pdf
fi

echo "Portainer:  http://127.0.0.1:19000"
echo "Stirling:   http://127.0.0.1:8080"
