# Snyk gate fixtures

- `snyk-agent-scan-skill-plugins-auth0-skills-auth0.json`: REAL snyk-agent-scan 0.5.1 output
  (auth0/agent-skills Actions run 48774324578, artifact `snyk-agent-scan-reports`), trimmed:
  the `servers` (skill text, ~2.5 MB) and `labels` arrays were emptied; the single real
  `W013` issue is kept verbatim. No credentials or personal data are present.
- All other inputs (W011, W012, clean, malformed) are synthetic and built in the tests
  by copying the real issue's shape (`code`, `message`, `reference`, `extra_data`).
