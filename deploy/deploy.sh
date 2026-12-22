#!/usr/bin/env bash
# Se ejecuta en EC2. El runner ya ha copiado compose.next.yaml.
set -euo pipefail

cd "$HOME/devops-inventario"
test -f .env
test -f compose.next.yaml
export API_IMAGE="${1:?Indica la imagen a desplegar}"

# Identidad del proyecto estable: no depende del nombre del fichero.
compose=(docker compose -p inventario -f compose.next.yaml)

# Comprobar y descargar antes de modificar contenedores.
"${compose[@]}" config -q
"${compose[@]}" pull api

# Si algo falla, conservar compose.yaml y release.env de la última
# ejecución correcta. El alumno puede recuperar esa versión manualmente.
"${compose[@]}" up -d --wait --wait-timeout 120
"${compose[@]}" ps

if [[ -f compose.yaml && -f release.env ]]; then
    cp compose.yaml compose.prev.yaml
    cp release.env release.prev.env
fi
mv compose.next.yaml compose.yaml
printf 'API_IMAGE=%s\n' "$API_IMAGE" > release.env
chmod 600 release.env
