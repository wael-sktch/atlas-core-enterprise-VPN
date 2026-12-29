# Atlas Core Enterprise

**Secure Remote Access | Identity & Access Management | Infrastructure Operations**

A working isolated lab using pfSense, OpenVPN, Windows Active Directory and NPS/RADIUS, a Linux Nginx web server, and VirtualBox NAT for outbound connectivity.

## Verified implementation
- VPN entry: host-only `192.168.3.2:1194/udp` from host `192.168.3.1`.
- Tunnel: `10.200.200.0/24`, certificate + AD credentials; NPS group `ATLAS-VPN-USERS`.
- DC01: `10.10.20.10`, AD/DNS/NPS; restricted administrative RDP TCP 3389.
- WEB01: `10.10.30.10`, Nginx HTTP TCP 80.
- Management network `10.10.40.0/24` restricted.
- WAN2: VirtualBox NAT `10.0.7.15`, gateway `10.0.7.2`.

## Portfolio
The `site/` directory is a GitHub Pages site. Every approved task is published as a structured case study through a pull request.

## Automation
1. Jira work item transitions to Done.
2. A Jira Automation **Send web request** action calls a GitHub `repository_dispatch` endpoint with event type `atlas_publish`.
3. GitHub Actions retrieves the issue from Jira using stored secrets, generates a sanitized draft Markdown case study, and opens a pull request.
4. A human reviews screenshots and content before merging.
5. Merge to `main` deploys GitHub Pages automatically.

A second independent automation is available for **lab syslog → detector → Jira incoming webhook → Incident**. It is not a SIEM.

**Setup:** See [SETUP.md](SETUP.md). **Security:** See [SECURITY.md](SECURITY.md).

> Jira integrations and incident automation are prepared, not yet deployed or tested against your accounts.
