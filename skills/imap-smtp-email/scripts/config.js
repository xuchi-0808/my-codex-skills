#!/usr/bin/env node

const os = require('os');
const path = require('path');

const CONFIG_ENV_VAR = 'IMAP_SMTP_EMAIL_CONFIG';
const CONFIG_DIR = 'imap-smtp-email';
const CONFIG_FILE = '.env';

function expandHome(value) {
  const text = String(value || '').trim();
  if (text === '~') {
    return os.homedir();
  }
  if (text.startsWith('~/')) {
    return path.join(os.homedir(), text.slice(2));
  }
  return text;
}

function resolveConfigPath(env = process.env) {
  const override = expandHome(env[CONFIG_ENV_VAR]);
  if (override) {
    return path.resolve(override);
  }

  const xdgConfigHome = String(env.XDG_CONFIG_HOME || '').trim();
  const configHome = xdgConfigHome && path.isAbsolute(xdgConfigHome)
    ? xdgConfigHome
    : path.join(os.homedir(), '.config');
  return path.join(configHome, CONFIG_DIR, CONFIG_FILE);
}

function loadConfig() {
  const configPath = resolveConfigPath();
  const result = require('dotenv').config({ path: configPath });
  if (result.error && result.error.code !== 'ENOENT') {
    throw new Error(`Unable to read email configuration at ${configPath}: ${result.error.message}`);
  }
  return configPath;
}

function getConfiguredEmail() {
  return String(process.env.SMTP_USER || process.env.SMTP_FROM || '').trim();
}

function main() {
  const action = process.argv[2];
  if (action === 'path') {
    process.stdout.write(`${resolveConfigPath()}\n`);
    return;
  }
  if (action === 'account') {
    loadConfig();
    const email = getConfiguredEmail();
    if (!email) {
      console.error(`无法从邮件配置读取 SMTP_USER / SMTP_FROM: ${resolveConfigPath()}`);
      process.exit(1);
    }
    process.stdout.write(`${email}\n`);
    return;
  }
  console.error('Usage: config.js path|account');
  process.exit(1);
}

if (require.main === module) {
  main();
}

module.exports = {
  CONFIG_ENV_VAR,
  resolveConfigPath,
  loadConfig,
  getConfiguredEmail,
};
