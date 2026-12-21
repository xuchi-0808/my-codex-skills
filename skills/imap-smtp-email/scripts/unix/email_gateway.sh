#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"
SMTP_JS="${SKILL_DIR}/scripts/smtp.js"
IMAP_JS="${SKILL_DIR}/scripts/imap.js"
CONFIG_JS="${SKILL_DIR}/scripts/config.js"

fail() {
  printf '{"success":false,"error_code":1,"message":"%s"}\n' "$1" >&2
  exit 1
}

if ! command -v node >/dev/null 2>&1; then
  fail "未检测到 node，无法运行 Codex 邮件网关"
fi

if [[ $# -lt 1 ]]; then
  fail "缺少命令；支持 send、test、inbox-check、inbox-search、inbox-fetch、inbox-download、inbox-mark-read、inbox-mark-unread、inbox-list-mailboxes"
fi

if [[ -r "${CONFIG_JS}" ]]; then
  ENV_FILE="$(node "${CONFIG_JS}" path)"
else
  fail "未找到配置解析脚本: ${CONFIG_JS}"
fi

if [[ ! -r "${ENV_FILE}" ]]; then
  fail "未找到可读的邮件配置文件: ${ENV_FILE}；可在本地创建该文件，或用 IMAP_SMTP_EMAIL_CONFIG 指定路径"
fi

COMMAND="$1"
shift

ACCOUNT_EMAIL=""
ARGS=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --account-email)
      if [[ $# -lt 2 ]]; then
        fail "--account-email 缺少参数"
      fi
      ACCOUNT_EMAIL="$2"
      shift 2
      ;;
    *)
      ARGS+=("$1")
      shift
      ;;
  esac
done

if ! CONFIGURED_EMAIL="$(node "${CONFIG_JS}" account)"; then
  fail "无法从邮件配置读取 SMTP_USER / SMTP_FROM: ${ENV_FILE}"
fi

if [[ -n "${ACCOUNT_EMAIL}" ]]; then
  ACCOUNT_LOWER="$(printf '%s' "${ACCOUNT_EMAIL}" | tr '[:upper:]' '[:lower:]')"
  CONFIGURED_LOWER="$(printf '%s' "${CONFIGURED_EMAIL}" | tr '[:upper:]' '[:lower:]')"
  if [[ "${ACCOUNT_LOWER}" != "${CONFIGURED_LOWER}" ]]; then
    fail "指定的发件账号与本地邮件配置不一致: ${ACCOUNT_EMAIL} != ${CONFIGURED_EMAIL}"
  fi
fi

case "${COMMAND}" in
  send|test)
    exec node "${SMTP_JS}" "${COMMAND}" "${ARGS[@]}"
    ;;
  inbox-check|check)
    exec node "${IMAP_JS}" check "${ARGS[@]}"
    ;;
  inbox-search|search)
    exec node "${IMAP_JS}" search "${ARGS[@]}"
    ;;
  inbox-fetch|fetch)
    exec node "${IMAP_JS}" fetch "${ARGS[@]}"
    ;;
  inbox-download|download)
    exec node "${IMAP_JS}" download "${ARGS[@]}"
    ;;
  inbox-mark-read|mark-read)
    exec node "${IMAP_JS}" mark-read "${ARGS[@]}"
    ;;
  inbox-mark-unread|mark-unread)
    exec node "${IMAP_JS}" mark-unread "${ARGS[@]}"
    ;;
  inbox-list-mailboxes|list-mailboxes)
    exec node "${IMAP_JS}" list-mailboxes "${ARGS[@]}"
    ;;
  *)
    fail "未知命令: ${COMMAND}"
    ;;
esac
