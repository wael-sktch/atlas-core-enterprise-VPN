# Publishing safety

- Never commit `.ovpn`, `.pfx`, private keys, RADIUS secrets, pfSense backups, API tokens, or raw authentication logs.
- Review every generated PR before merging; generated content is a draft, not a security approval.
- Add only screenshots that have been manually sanitized. No automatic raw Jira attachment downloads.
- Jira work item descriptions can contain secrets. The publisher intentionally exports **only** key, summary, type, status and selected labels, not the raw description or comments.
- The GitHub site is public. Keep operational details, internal DNS, accounts and unredacted logs private if the lab later becomes externally accessible.
- Revoke tokens immediately if exposed.
