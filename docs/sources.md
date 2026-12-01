# Sources

The facts the kit relies on, grouped, with where they come from. Checked 2026-10-13 unless a
row or heading gives another date. Anything still unproven is listed in [dry-run-checklist.md](dry-run-checklist.md) as
"(check on the dry run)".

## Claude Code (2.1.296 latest, 2.1.287 stable)

| Fact | Source |
|---|---|
| `-p` skips the trust dialog; settings files that fail validation are silently ignored in `-p`. | `claude --help` (2.1.296); https://code.claude.com/docs/en/cli-reference |
| In an untrusted folder, project `permissions.allow` rules aren't used; deny and ask rules still apply. Trust is accepted by running `claude` there once. | https://code.claude.com/docs/en/permissions |
| Deny rules block in every mode, including `bypassPermissions`. An allow rule can't override a deny rule. | https://code.claude.com/docs/en/permission-modes ; https://code.claude.com/docs/en/permissions |
| Bash rule wildcards; a rule with two wildcards doesn't match the bare command; `/full/path` and `sh -c` get past text rules. `Read(~/path)` anchors at home. | https://code.claude.com/docs/en/permissions |
| Hooks: `args` makes a command hook run directly, without a shell; `${CLAUDE_PROJECT_DIR}` is substituted; exit 2 blocks a PreToolUse call and stderr is the reason; other non-zero exits don't block. | https://code.claude.com/docs/en/hooks |
| A SessionStart hook's plain-text output is added to Claude's context (checked 2026-11-12). | https://code.claude.com/docs/en/hooks |
| The kit's `.claude/settings.json` validates against the published settings schema (0 errors). | https://json.schemastore.org/claude-code-settings.json |
| Project skills live in `.claude/skills/<name>/SKILL.md`; `/name` works in `-p`; Claude never reads `.agents/`. | https://code.claude.com/docs/en/skills ; https://code.claude.com/docs/en/headless ; https://code.claude.com/docs/en/memory |
| A project skill named like a built-in command replaces it in a terminal session; `/help` and `/tasks` are built-ins. | https://code.claude.com/docs/en/skills ; https://code.claude.com/docs/en/commands |
| `CLAUDE.md` containing `@AGENTS.md` is the robust way to share rules. | https://code.claude.com/docs/en/memory |
| `claude auth status` prints JSON and exits 0 when logged in, 1 when not. | https://code.claude.com/docs/en/cli-reference |
| `claude setup-token` makes a one-year token for `CLAUDE_CODE_OAUTH_TOKEN` (model requests only). | https://code.claude.com/docs/en/authentication |
| Native installer puts the launcher at `~/.local/bin/claude`; needs macOS 13+ (rechecked 2026-11-12). | https://code.claude.com/docs/en/setup |
| Claude Code is included with Pro, Max, Ultra and every Team seat (checked 2026-11-12). | https://support.claude.com/en/articles/11145838 |
| On personal plans, Anthropic trains on chats, Claude Code included, when the user's "Help improve our AI models" setting is on (checked 2026-11-12). | https://code.claude.com/docs/en/data-usage |

## Codex (0.162.1)

| Fact | Source |
|---|---|
| `.rules` files in `~/.codex/rules/` load for every project; `prefix_rule(...)` in Starlark; `forbidden` beats `prompt` and `allow`; a pattern element can be a list of alternatives. | https://learn.chatgpt.com/docs/agent-configuration/rules |
| The kit's rules file gives `forbidden` for every send and Keychain read, and no match for reads or draft creation. | `codex execpolicy check` with codex-cli 0.162.1 |
| `AGENTS.md` is read from the project root down to the working folder; skills are read from `.agents/skills` and symlinked skill folders are followed. | https://learn.chatgpt.com/docs/agent-configuration/agents-md ; https://learn.chatgpt.com/docs/build-skills |
| `workspace-write` keeps network access off unless enabled. | https://learn.chatgpt.com/docs/agent-approvals-security |
| `codex login status` exits 0 when logged in, 1 when not. | https://learn.chatgpt.com/docs/auth ; `codex-rs/cli/src/login.rs` |

## T3 Code (v0.1.9 latest stable, 2026-11-11)

The first four rows were checked 2026-11-12; the rest were read at v0.0.45 on 2026-10-13.

| Fact | Source |
|---|---|
| Latest stable is v0.1.9, released 2026-11-11. The kit installs whatever release is latest, not a pinned one. | https://github.com/pingdotgg/t3code/releases/latest |
| The Mac app is `T3 Code (Beta).app` since v0.1.0 (before that, `T3 Code (Alpha).app`); Homebrew cask `t3-code`. | https://github.com/pingdotgg/t3code/releases/latest ; https://formulae.brew.sh/api/cask/t3-code.json |
| The desktop update feed is `latest-mac.yml`, with a sha512 for each file. | https://github.com/pingdotgg/t3code/releases/latest |
| The app offers its own updates, with a button. | https://github.com/pingdotgg/t3code/releases/latest |
| At v0.0.45 the app was signed with a Developer ID (T3 Tools, Inc.). | https://github.com/pingdotgg/t3code/releases/tag/v0.0.45 |
| New threads default to Full access (Settings > General > New threads > Permissions): Claude `bypassPermissions`, Codex `never` + `danger-full-access`. | t3code `docs/user/permission-modes.md`; `ClaudeAdapter.ts`; `CodexSessionRuntime.ts` |
| Composer: `/` for commands, `$` for skills; Claude skills come from the project's `.claude/skills`. | t3code `docs/user/composer.md`; `docs/user/providers-claude.md` |
| Claude Code isn't bundled; T3 finds CLIs on the login shell's PATH. | t3code `docs/user/install.md`; `pnpm-workspace.yaml` |
| T3 tells every agent it runs that it can embed images with Markdown image syntax and absolute file paths, and gives agents inside T3 the `html_preview` and `html_render` tools, which show a finished HTML page (chart, diagram, mock-up) in the thread. (Read 2026-12-01.) | `packages/provider-core/src/server/runtimeInstructions.ts` and `apps/server/src/mcp/toolkits/html/tools.ts` at t3code v0.1.13 ; t3code `docs/user/outside-agents.md` |

## Google

| Fact | Source |
|---|---|
| New project; its Location must be the Workspace organization for an Internal app. | https://developers.google.com/workspace/guides/create-project ; https://support.google.com/cloud/answer/15544987 |
| Enable-API deep links for Gmail, Calendar and Drive. | https://developers.google.com/workspace/guides/enable-apis |
| Google Auth platform: Branding, Get Started, App name, User support email, Audience Internal, Contact Information, the User Data Policy agreement, Create. Internal apps list no scopes. | https://developers.google.com/workspace/guides/configure-oauth-consent |
| Clients, Create Client, Desktop app, Name, Create. | https://developers.google.com/workspace/guides/create-credentials |
| The client secret can be viewed and downloaded only once; the "Use this client for an AI-powered agent" checkbox; inactive clients are deleted after six months. | https://support.google.com/cloud/answer/6158849 ; https://support.google.com/cloud/answer/15549257 |
| `org_internal` error for users outside the organization. | https://support.google.com/cloud/answer/15544987 |
| Admin console: Security > Access and data control > API controls > Settings > Trust internal apps; up to 24 hours. | https://knowledge.workspace.google.com/admin/apps/control-which-apps-access-google-workspace-data |
| Scope wording: `gmail.compose` "Manage drafts and send emails"; `calendar.readonly`; `drive.readonly`. | https://developers.google.com/workspace/gmail/api/auth/scopes ; https://developers.google.com/workspace/calendar/api/auth ; https://developers.google.com/workspace/drive/api/guides/api-specific-auth |
| Internal apps need no Google verification, even for restricted scopes. | https://developers.google.com/identity/protocols/oauth2/production-readiness/overview |

## gws (0.22.5)

| Fact | Source |
|---|---|
| Release v0.22.5 assets and SHA-256; the OAuth client file is `~/.config/gws/client_secret.json`; `--scopes` needs full scope URLs; login prints the URL rather than opening a browser. | https://github.com/googleworkspace/cli (README, `src/auth_commands.rs`, `src/oauth_config.rs`) |
| Open Mac issues: #695 (Cmd-clicked login URL fails), #886 (login deleted when decryption fails), #729 (Drive 403 for non-members of the project). | https://github.com/googleworkspace/cli/issues |
| `--output` must be inside the current folder, else a validation error. | gws 0.22.5, run locally |
| `+triage --format json` returns `messages[]` with `id`, `from`, `subject`, `date`; `+read --format json` returns `thread_id`, `from`, `to`, `cc`, `subject`, `date`, `body_text`. | gws v0.22.5 source: `helpers/gmail/triage.rs`, `helpers/gmail/mod.rs` |
| `calendar +agenda --dry-run` still calls the API. | gws 0.22.5, run locally |

## Slack

| Fact | Source |
|---|---|
| Manifest: `display_information.name` (max 35 characters) required; `description` max 140; no bot user needed; omit `long_description`. | https://docs.slack.dev/reference/app-manifest |
| A create link with `?new_app=1&manifest_yaml=<encoded>` pre-fills the manifest; then workspace, Next, Create. | https://docs.slack.dev/app-manifests/configuring-apps-with-app-manifests |
| OAuth & Permissions, Install to Workspace, Allow, token under OAuth Tokens. | https://docs.slack.dev/app-management/quickstart-app-settings |
| User tokens start with `xoxp-`; token rotation can't be turned off once on. | https://docs.slack.dev/authentication/tokens ; https://docs.slack.dev/authentication/using-token-rotation |
| The ten scopes all support user tokens; `search:read` is user-only. | https://docs.slack.dev/reference/scopes |
| Internal apps keep Tier 3 limits on `conversations.history` and `conversations.replies`. | https://docs.slack.dev/changelog/2025/05/29/rate-limit-changes-for-non-marketplace-apps |

## Claude admin and Claude in Chrome

| Fact | Source |
|---|---|
| Claude Code is included with every Team plan seat (and with Pro and Max: see Claude Code above). | https://support.claude.com/en/articles/11845131-use-claude-code-with-your-team-or-enterprise-plan |
| "You haven't been added to your organization yet" means the seat lacks Claude Code. | https://code.claude.com/docs/en/admin-setup |
| Remote Control is off by default on Team; an Owner turns it on at claude.ai/admin-settings/claude-code. | https://code.claude.com/docs/en/remote-control |
| Claude in Chrome is on by default for Team; it won't enter sensitive data and asks before downloads, authorizations and financial sites. | https://support.claude.com/en/articles/13065128-claude-in-chrome-admin-controls ; https://support.claude.com/en/articles/12902428-use-claude-in-chrome-safely ; https://support.claude.com/en/articles/12902446-claude-in-chrome-permissions-guide |

## Linux servers (checked 2026-11-30)

| Fact | Source |
|---|---|
| T3's CLI installer (`curl -fsSL https://t3.codes/install.sh \| sh`) puts `t3` in `~/.local/bin`, needs only sh, tar, sha256sum or shasum and curl or wget (no Node), takes the newest stable release unless `T3CODE_VERSION` is set, and checks the archive against the release's `SHA256SUMS`. Linux x64 and arm64. | https://t3.codes/install.sh (read 2026-11-30) ; https://github.com/pingdotgg/t3code/blob/main/docs/user/install.md |
| `t3 service install` installs and starts (or repairs) T3 as a background user service; on Linux it needs systemd user services with lingering; never run T3 as root. New services bind to localhost only. `service.env` cannot override `PATH`. `t3 service status` lists problems as `[service-stopped]`, `[service-disabled]`, `[linger-disabled]`, `[restart-pending]` … | https://github.com/pingdotgg/t3code/blob/v0.1.13/docs/user/background-service.md |
| On Linux, `t3 service install` turns lingering on itself when it is off (`loginctl enable-linger --no-ask-password <uid>`; if refused, its error names `sudo loginctl enable-linger "$(id -un)"`) and sets `XDG_RUNTIME_DIR=/run/user/<uid>` when it is missing. Ubuntu 24.04's polkit default allows `set-self-linger` for any user (`allow_any` yes). | `apps/server/src/cloud/bootService.ts` at t3code v0.1.13 ; `/usr/share/polkit-1/actions/org.freedesktop.login1.policy` on Ubuntu 24.04 (2026-11-30) |
| T3 Connect is T3's recommended remote access. On a headless host `t3 connect` (the same as `t3 up --connect`) installs the relay client (`cloudflared`) without asking, signs in with a printed URL and code finished on any device (automatic over SSH or without a terminal), saves the link, then restarts the service after a yes and waits until "T3 Connect is reachable". Other devices sign in to the same T3 Connect account (app.t3.codes or the apps) and pick the environment. | https://github.com/pingdotgg/t3code/blob/v0.1.13/docs/user/remote-access.md ; `apps/server/src/cli/up.ts` and `connect.ts` at t3code v0.1.13 |
| The link lives in T3's own settings store, not the service unit: the server reads it and starts the tunnel each time it starts ("A running service reads … its T3 Connect link only when it starts"), so it survives restarts and reboots. Signing out of T3 Connect doesn't stop the service. | `apps/server/src/cli/up.ts`, `cloud/CliState.ts`, `cloud/managedTunnelStartup.ts` at t3code v0.1.13 ; https://github.com/pingdotgg/t3code/blob/v0.1.13/docs/user/background-service.md |
| By default any device signed in to the account can connect; "Require approval for new devices" (Settings → Sharing & access) makes new devices show a code to approve (`t3 auth connect-device approve <code>`). Free accounts link up to 3 hosts (phones and browsers don't count). `cloudflared` connects outbound on TCP and UDP 7844; `t3 connect status` names the failing stage. Traffic goes over a Cloudflare tunnel; T3's relay coordinates the link without proxying sessions. | https://github.com/pingdotgg/t3code/blob/v0.1.13/docs/user/remote-access.md ; …/t3-connect-troubleshooting.md ; …/faq.md |
| `t3 status --json` prints `service.supported`, `service.installed` and `connect` (`{"enabled", "revoked"}`, or null in builds without T3 Connect), reads settings only and tests no connection; `t3 connect status --json` adds a live reachability probe (up to 30 s). `t3 project add <path> --title`; `t3 update --yes` restarts the service from a script. | `t3 --help` and subcommand help, t3 v0.1.13 (2026-11-30) ; `apps/server/src/cli/up.ts` and `connect.ts` at t3code v0.1.13 |
| Without extra setup, T3 runs its service at `OOMScoreAdjust=100` and sets each agent's OOM score adjustment to 800, making agents more likely to be killed than the server (the score also depends on memory use). `t3 service protect` (Linux with systemd) makes the server less likely to stop: systemd drop-ins give the server's cgroups `MemoryLow` (best effort), the user manager and `t3code.service` `OOMScoreAdjust=-900` (the kernel can still kill it as a last resort), the user's other services `DefaultOOMScoreAdjust=200` (systemd 250 or newer; Ubuntu 22.04 has 249), and with a yes SSH too (`system.slice` `MemoryLow=512M`; `ssh.service` `MemoryLow=256M` and `OOMScoreAdjust=-900`). It runs as the user that runs T3 and calls `sudo /bin/sh -c …` itself; as root it refuses ("Run `t3 service protect` as the user that runs T3 Code, without sudo"). v0.1.13 has no mode for a separate admin (a request for one was closed and sent to Discussions). The OOM score applies after `t3 service restart`; `--undo` removes it. `t3 service status` prints `Memory protection: on`, `on (t3 service protect)`, `off, <cgroup> grants none. …` or `unavailable, …`, then `OOM score: N`. | https://github.com/pingdotgg/t3code/blob/main/docs/user/background-service.md ; `apps/server/src/cli/service.ts`, `cloud/serviceProtection.ts`, `cloud/bootService.ts` and `packages/shared/src/AgentScope.ts` at t3code v0.1.13 (read 2026-12-01) ; https://github.com/pingdotgg/t3code/issues/41476 ; systemd `man/systemd-system.conf.xml` at v255 (`DefaultOOMScoreAdjust=` added in v250) |
| T3 servers are updated from the sidebar's Update button or Settings, Environments, or `t3 update` on the host. | https://github.com/pingdotgg/t3code/blob/main/docs/user/updating.md |
| Claude Code supports Ubuntu 20.04+ and Debian 10+, x64 or ARM64, 4 GB+ RAM; the same `install.sh` serves macOS and Linux; on Linux the login is stored in `~/.claude/.credentials.json` (0600). If the browser doesn't open, Claude shows the login URL and takes a pasted code. | https://code.claude.com/docs/en/setup ; https://code.claude.com/docs/en/authentication |
| Codex's `install.sh` serves Mac and Linux (x86_64 and arm64 builds). | https://github.com/openai/codex/blob/main/README.md |
| On a machine without a browser, `codex login --device-auth` signs in with a one-time code; device code login must first be turned on in the person's ChatGPT security settings (or by a workspace admin). | https://learn.chatgpt.com/docs/auth ; `codex login --help`, codex-cli 0.172.0 (2026-11-30) |
| Claude Code applies `Read(path)` deny rules to Grep and Glob on a best-effort basis; `Grep(path)` rules don't match. | https://code.claude.com/docs/en/permissions |
| gws v0.22.5 publishes `google-workspace-cli-{x86_64,aarch64}-unknown-linux-gnu.tar.gz`; their SHA-256 values match the release's `.sha256` files. | https://github.com/googleworkspace/cli/releases/tag/v0.22.5 (GitHub API asset digests, 2026-11-30) |
| The freedesktop.org trash: the home trash is `$XDG_DATA_HOME/Trash` (default `~/.local/share/Trash`; the kit always uses the default), with `files/` plus `info/<name>.trashinfo` holding `[Trash Info]`, `Path=` (URL-escaped) and `DeletionDate=` (`YYYY-MM-DDThh:mm:ss`, local time); the info file is created first with `O_EXCL` to claim the name. | https://specifications.freedesktop.org/trash/latest/ |

## macOS

| Fact | Source |
|---|---|
| macOS 27 supports Apple silicon only; macOS 26 is the last for Intel. | https://www.macrumors.com/2026/09/10/macos-27-golden-gate-release-date/ |
| `tmutil destinationinfo` needs no root; `latestbackup` does. | https://keith.github.io/xcode-man-pages/tmutil.8.html |
| Command Line Tools Python is 3.9.6; `/usr/bin/python3` is a shim that offers to install them. | https://developer.apple.com/forums/thread/838682 ; https://docs.python.org/3/using/mac.html |
| `display notification` is attributed to Script Editor, whose notifications must be allowed. | https://forum.latenightsw.com/t/trying-to-use-terminal-for-display-notification/5068 |
| `security add-generic-password ... -w` at the end prompts for the value. | https://keith.github.io/xcode-man-pages/security.1.html |
| launchd runs a missed `StartCalendarInterval` job once on wake; use `bootstrap`/`bootout`. | https://keith.github.io/xcode-man-pages/launchd.plist.5.html ; https://keith.github.io/xcode-man-pages/launchctl.1.html |
| Background items appear in System Settings > General > Login Items. | https://support.apple.com/guide/mac-help/mh15189/mac |

## Data handling

| Fact | Source |
|---|---|
| Anthropic: "By default, we will not use your inputs or outputs from our commercial products" (page last updated 2026-08-18); feedback is the exception. | https://privacy.claude.com/en/articles/7996868-is-my-data-used-for-model-training |
| Anthropic, personal plans: chats, Claude Code included, are used for training when "Help improve our AI models" is on (checked 2026-11-12). Where the setting sits in claude.ai is still to confirm on the dry run. | https://code.claude.com/docs/en/data-usage |
| OpenAI: no training on ChatGPT Business, Enterprise or Edu content by default, Codex included; personal plans share data unless "Improve the model for everyone" is off. Seen in search results only: the pages block automated reading, so check by hand. | https://help.openai.com/en/articles/8798634 ; https://help.openai.com/en/articles/7730893-data-controls-in-chatgpt |
