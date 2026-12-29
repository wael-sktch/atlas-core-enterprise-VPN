# Setup guide

## A. GitHub repository and Pages
1. Create a public GitHub repository named `atlas-core-enterprise`.
2. Upload the entire contents of this package, including hidden `.github` and `.gitignore` directories.
3. Repository → Settings → Pages → Build and deployment → Source: **GitHub Actions**.
4. Repository → Settings → Actions → General → Workflow permissions: permit read/write for `GITHUB_TOKEN` if your repository allows it. The workflow requests `contents: write` and `pull-requests: write`.
5. Push to `main`. The **Deploy Atlas Portfolio** workflow publishes `site/` to GitHub Pages.
6. Review the live site before sharing publicly. Images are deliberately absent until you add sanitized screenshots.

## B. Jira account integration
1. Create/configure a Jira Cloud or JSM project with key `ATLASSEC` (or change the configuration).
2. Create an Atlassian API token for a dedicated integration account with **read issue** permission. Keep the token secret.
3. Add repository Actions secrets:
   - `JIRA_BASE_URL`: `https://YOUR-SITE.atlassian.net`
   - `JIRA_EMAIL`: integration account email
   - `JIRA_API_TOKEN`: API token
4. Create a GitHub fine-grained personal access token limited to this repository with **Contents: Read and write** (for dispatch events). In Jira Automation, store it in a secured Send web request header. Do not paste it in a work item.
5. Jira project → Automation → Create rule:
   - Trigger: **Work item transitioned** to Done.
   - Condition: Project key = `ATLASSEC`; add a field/label `portfolio-approved` before dispatch.
   - Action: **Send web request** to `https://api.github.com/repos/OWNER/atlas-core-enterprise/dispatches`
   - Method POST, headers `Accept: application/vnd.github+json`, `Authorization: Bearer <token>`, `X-GitHub-Api-Version: 2022-11-28`, `Content-Type: application/json`.
   - Body: `{ "event_type": "atlas_publish", "client_payload": { "issue_key": "{{issue.key}}" } }`
6. Move one approved test issue to Done. The **Jira to Portfolio Draft** workflow creates a PR. Verify that it includes only allowed content.
7. Add sanitized images manually to `site/assets/` in the PR and link them from the generated page. Review, then merge. The site redeploys automatically.

## C. Jira incoming incident automation
1. Create a JSM Incident work item type (or use Task) with the appropriate project permissions.
2. Jira → Automation → Incoming webhook → Create work item; map `{{webhookData.incident_kind}}`, `{{webhookData.severity}}`, `{{webhookData.affected_user}}`, `{{webhookData.event_count}}` and `{{webhookData.correlation_id}}` into the description.
3. Store the incoming webhook URL and token on the lab automation host as environment variables `JIRA_WEBHOOK_URL` and `JIRA_WEBHOOK_TOKEN`. Never commit them.
4. Run `scripts/detect_vpn.py` on **sanitized** sample logs first. Adapt `FAIL_PATTERN` to the exact pfSense/OpenVPN syslog format before enabling live collection.
5. Configure rsyslog to receive only selected pfSense logs over the isolated Servers VLAN, then feed a local log file to the detector. Secure the log file and firewall the collector port.
6. Verify one incident per user/source/window; verify that a Jira outage does not discard the local pending event.

## D. Verification
- GitHub Actions: deploy succeeds after push to main.
- Jira dispatch: one approved Done issue generates one PR, not a public post.
- Review and merge: case study appears on Pages.
- Failed VPN login test: detector creates one Jira incident and no secrets leak.

**Note:** This package cannot create cloud accounts, tokens, repositories or Jira rules without authenticated access. Those steps must be completed in your own accounts.
