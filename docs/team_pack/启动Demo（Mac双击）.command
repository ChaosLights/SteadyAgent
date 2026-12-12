#!/bin/bash
cd "$(dirname "$0")/app" || exit 1
export PATH="$HOME/.local/bin:$PATH"
if ! command -v uv >/dev/null 2>&1; then
  echo "[1/3] First run: installing uv (it sets up Python for us) ..."
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
fi
echo "[2/3] Preparing the environment. First run: a few minutes. Later: a few seconds."
if ! uv sync --python 3.12 --frozen --no-dev; then
  echo "Setup failed. Take a screenshot of this window and send it to Can."
  read -r; exit 1
fi
echo
echo "[3/3] Demo running at http://localhost:8501"
echo "      Keep this window open. Close it to stop the demo."
echo
[ -z "$STEADY_NO_BROWSER" ] && (sleep 8; open "http://localhost:8501") &
uv run --python 3.12 --frozen --no-dev streamlit run demo/app.py
