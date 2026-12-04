#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

usage() {
    echo "Usage: ./setup-development.sh [setup | run [uvicorn options] | help]"
}

case "${1:-setup}" in
    setup)
        if (( $# > 1 )); then usage >&2; exit 2; fi
        version=$(<../.python-version)
        if ! command -v pyenv >/dev/null; then
            echo "Setup requires pyenv on PATH." >&2
            exit 1
        fi
        if [[ -d .venv ]]; then
            if [[ ! -x .venv/bin/python ]] || [[ $(.venv/bin/python -V) != "Python $version" ]]; then
                echo "Move the existing .venv aside and rerun setup for Python $version." >&2
                exit 1
            fi
        else
            pyenv install -s "$version"
            PYENV_VERSION="$version" pyenv exec python -m venv .venv
        fi
        .venv/bin/python -m pip install -r requirements.txt
        echo "Ready. Start the scraper with ./setup-development.sh run"
        ;;
    run)
        shift
        if [[ ! -x .venv/bin/uvicorn ]]; then
            echo "Run ./setup-development.sh setup first." >&2
            exit 1
        fi
        exec .venv/bin/python -m uvicorn scraper.main:app --reload --port 8001 "$@"
        ;;
    help|-h|--help) usage ;;
    *) usage >&2; exit 2 ;;
esac
