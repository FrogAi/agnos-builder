#!/bin/bash -e

echo "installing uv..."

export XDG_DATA_HOME="/usr/local"

curl -LsSf https://astral.sh/uv/install.sh | sh

PYTHON_VERSION="3.12"

# uv requires virtual env either managed or system before installing dependencies
uv venv $XDG_DATA_HOME/venv --seed --python-preference only-system --python=$PYTHON_VERSION

# openpilot 0.9.7 needs Python 3.11 and its own packages, which sit beside the venv
curl -LsSf "https://github.com/astral-sh/python-build-standalone/releases/download/20261215/cpython-3.11.18%2B20261215-aarch64-unknown-linux-gnu-install_only_stripped.tar.gz" -o /tmp/python3.11.tar.gz
echo "d7724ebe89a9e37ebd1e973f618c691dc434dd588994b41847215689a2e3bba0  /tmp/python3.11.tar.gz" | sha256sum -c
mkdir /usr/local/python3.11
tar -xzf /tmp/python3.11.tar.gz -C /usr/local/python3.11 --strip-components=1
PYOPENCL_CL_PRETEND_VERSION=2.0 /usr/local/python3.11/bin/pip install --no-cache-dir --no-deps \
  --build-constraint /tmp/agnos/python3.11/build-requirements.txt -r /tmp/agnos/python3.11/requirements.txt
