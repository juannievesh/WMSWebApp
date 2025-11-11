#!/usr/bin/env bash
# Instalación de Terraform usando tfenv.
# Diseñado para los laboratorios de ISIS2503 (Arquitectura de Software).
# Dependencias: git, curl (para tfenv), y permisos para crear enlaces en ~/bin.

set -euo pipefail

if command -v terraform >/dev/null 2>&1; then
	echo "Terraform ya está instalado:"
	terraform --version
	exit 0
fi

# Clona tfenv si no existe ya
if [ ! -d "${HOME}/.tfenv" ]; then
	git clone https://github.com/tfutils/tfenv.git "${HOME}/.tfenv"
else
	echo "tfenv ya existe en ${HOME}/.tfenv"
fi

mkdir -p "${HOME}/bin"
ln -sf "${HOME}/.tfenv/bin/"* "${HOME}/bin/"

# Asegurar que ~/bin esté en PATH
if ! echo "$PATH" | tr ":" "\n" | grep -q "^${HOME}/bin$"; then
	echo "Añade 'export PATH=\"\$HOME/bin:\$PATH\"' a tu shell rc para usar tfenv/terraform."
fi

tfenv install
tfenv use latest

mkdir -p "${HOME}/.terraform.d/plugin-cache"

if ! grep -q "plugin_cache_dir" "${HOME}/.terraformrc" 2>/dev/null; then
	echo 'plugin_cache_dir = "$HOME/.terraform.d/plugin-cache"' >> "${HOME}/.terraformrc"
fi

terraform --version

