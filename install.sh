#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_SRC="${REPO_DIR}/skills"
AGENTS_DIR="${HOME}/.agents/skills"
GEMINI_DIR="${HOME}/.gemini/config/skills"
CLAUDE_DIR="${HOME}/.claude/skills"

mkdir -p "${AGENTS_DIR}" "${GEMINI_DIR}" "${CLAUDE_DIR}"

for skill_path in "${SKILLS_SRC}"/*; do
  [ -d "${skill_path}" ] || continue
  skill_name="$(basename "${skill_path}")"

  ln -sfn "${skill_path}" "${AGENTS_DIR}/${skill_name}"
  ln -sfn "${skill_path}" "${GEMINI_DIR}/${skill_name}"
  ln -sfn "${skill_path}" "${CLAUDE_DIR}/${skill_name}"
  echo "已链接技能: ${skill_name}"
done

if ! command -v uv >/dev/null 2>&1; then
  echo "提示: 未检测到 uv，运行脚本前请先安装 uv: curl -LsSf https://astral.sh/uv/install.sh | sh"
fi
