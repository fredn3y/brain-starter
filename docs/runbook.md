# Setup runbook

How to set up a brain with someone in one session (in person or over a video call), support them
afterwards, and ship fixes. Run [dry-run-checklist.md](dry-run-checklist.md) on your own Mac
before the first real session and after any big kit change.

The default is memory only: T3 Code, Claude Code and the `~/brain` folder. Google, Slack and the
morning brief are add-ons, covered at the end. To give someone a brain on a small Linux server
instead of their Mac, see "On a Linux server" below.

## Before the session

Check these a few days ahead. Each "no" is a blocker to solve first.

| Check | Why |
|---|---|
| A Mac on macOS 13 or newer. Note the model and chip. | Claude Code's native installer needs macOS 13+. macOS 27 runs on Apple silicon only; macOS 26 is the last release for Intel Macs. |
| Apple's Command Line Tools installed beforehand (`xcode-select -p` prints a path; if not, `xcode-select --install`) | The `brain` command runs on Apple's Python (3.9). The download takes 5 to 30 minutes and may ask for the Mac password, so don't leave it for the session. |
| Any paid Claude plan: Pro, Max or Team | Claude Code is included with each. On a Team plan, a seat without it shows "You haven't been added to your organization yet" and the plan's Owner must fix it (setup prompt A). |
| On a personal plan (Pro or Max): look together at the "Help improve our AI models" setting at claude.ai, under Settings, Privacy | Anthropic trains on personal-plan chats, Claude Code included, when it's on. It doesn't on Team plans. The user decides; make sure they know. |
| Company-managed Mac (MDM)? | IT may block installers or Keychain prompts. |
| At least 2 GB free disk | Tools, snapshots and logs. |
| Time Machine is on, or the user is willing to turn it on | The brain folder holds their notes and tasks. |

## The session (about 30 to 40 minutes)

| Time | Step | Done when |
|---|---|---|
| 2 min | Explain it: it remembers who they are, their goals, the people they work with, how they write and their tasks. It drafts; it never sends. Nothing else is connected unless they ask later. | They can say what it remembers and that they always press Send. |
| 5 min | Terminal: run the install line from the README. It fetches only Claude Code and T3 Code. | The installer finishes and prints its next steps. |
| 3 min | Open a new Terminal window. `cd ~/brain && claude`: they trust the folder, log in with their Claude account (Claude account with subscription, Authorize), type `/exit`. | `claude auth status --text` shows their login. |
| 2 min | Open T3 Code. Add the `brain` folder as a project, start a Claude thread, type "set me up". | The `onboard` skill starts with a health check. |
| 10 min | Interview: fills `me.md`, `strategy.md` and their timezone, days and hours. | They have approved both files. |
| 5 min | People: they name the people they work with. | They have approved `people.md`. |
| 5 min | Voice: they paste two or three things they've written, or skip. | They have approved `voice.md`, or skipped it. |
| 5 min | First tasks: what's on their plate. Decisions become cards with a suggested answer; waits get a follow-up date. Then they ask "what needs me today?". | Task files they chose, and they've seen "what needs me?" list what's theirs. |
| 2 min | Wrap up: how to ask, `brain doctor`, `brain report`, updates, extras. | `brain doctor` shows no problems and they know how to reach you. |

Leave the user with:
- their brain remembers them; they tell it when something changes;
- they always press Send;
- "what needs me?" lists what's waiting on them, and they can reply by number;
- at the start of a Claude chat it offers updates; they say yes;
- "something's wrong" in a chat starts the troubleshoot skill; `brain report` makes a file for you;
- Google, Slack and a morning brief are there if they ask.

## Add-on session: the company brain (about 45 minutes more)

For someone who wants their mail, calendar, Drive and Slack read, and a morning brief. Check
these first, as well as the list above:

| Check | Why |
|---|---|
| The user is a Google Workspace admin, or one is on call, and signs in with a company Google account | The Google sign-in is an Internal app in their company's Google Cloud organization. A personal Gmail account can't do this. |
| Claude in Chrome works in the user's Chrome | Setup uses it for Google Cloud and Slack. It's on by default for Team (Organization settings > Claude in Chrome). |
| The user can install apps in Slack, or an admin can approve one | The Slack app is internal, user-token only, read-only. |
| Company-managed Mac: IT allows the brain's background item (`local.brain-starter.catchup`) | The morning brief runs from it. |
| ChatGPT plan, if the user will use Codex | Business plans and personal plans handle data differently (see [security.md](security.md)). Codex is optional: `brain tools install codex`, then `codex login` (on a server, `codex login --device-auth`, after they turn on device code login in their ChatGPT security settings). |

| Time | Step | Done when |
|---|---|---|
| 15 min | "Connect Google": setup prompt B in Claude in Chrome, then `brain google connect` in Terminal (it fetches the Google tool if needed), then `brain google status`. | Gmail, Calendar and Drive show as connected. |
| 10 min | "Connect Slack": `brain slack create-app`, setup prompt C, `brain secret set slack --gui`, `brain slack whoami`. | `whoami` shows the user's workspace and name. |
| 15 min | Refresh `people.md`, `voice.md` and tasks from recent mail, Slack and calendar. | They have approved the additions. |
| 5 min | "Turn on my morning brief": brief time, `brain schedule install`, `brain notify-test`, first brief with `brain brief --detach` (it takes 1 to 3 minutes). | The user has read their first brief. |

Leave them with: the brief arrives on workdays at their brief time, or soon after they open the
Mac; it says when an update is out.

## On a Linux server

The same brain on a small cloud server the person reaches from their browser: T3 Code runs there
as a background service, reached through T3 Connect (T3's own remote access); Claude Code and
`~/brain` sit beside it. An admin (someone with `sudo` on the server) prepares it; the kit itself
never uses `sudo`. Memory only by default: the morning brief schedule isn't available on Linux
yet. Google works with one extra step (see Afterwards).

### What the admin prepares (once, with sudo)

| Step | Command or check | Why |
|---|---|---|
| Ubuntu 22.04 or 24.04 LTS, x86_64 or arm64, 4 GB RAM or more, 10 GB free | `lsb_release -d`, `uname -m`, `free -h` | Claude Code needs Ubuntu 20.04+ and 4 GB; the kit needs Python 3.9+, which 22.04 has. |
| Provider snapshots or backups on | the hosting provider's console | There is no Time Machine: it is the only undo for a real delete. |
| A plain user for the person, without sudo | `sudo adduser --disabled-password alice` | The brain runs as them; never as root. |
| A way to log in as them | put your SSH public key in `/home/alice/.ssh/authorized_keys` (owned by alice, mode 600) | You run the installer as them over SSH. |
| Basic tools (usually there already) | `sudo apt-get install -y curl tar gzip python3` | T3's installer and the kit's downloads. The installer names anything missing. |
| Lingering on for the person, only if the install says so | `sudo loginctl enable-linger alice` | T3's background service needs lingering to start at boot and keep running after logout. `t3 service install` turns it on by itself; if the server's policy refuses, the install's `t3:` line names this command. |
| Outbound TCP and UDP port 7844 open | the provider's firewall rules | T3 Connect's tunnel (`cloudflared`) connects out to Cloudflare on 7844; nothing inbound is opened. If 7844 can't be opened, T3 also supports Tailscale instead (T3's remote-access docs). |

### The install (as the person, over SSH; about 10 minutes)

1. `ssh alice@server`, then paste the install line from the README. It installs Claude Code, the
   `t3` command (T3's own installer, current release), T3's background service, and `~/brain`,
   and adds `~/brain` to T3's projects. Re-running it is safe.
2. Log out and back in (so `~/.profile` puts `brain` on the PATH), then `brain doctor`. Expect
   only `claude login` and `claude trust` to need doing.
3. Claude login, best done on a call with the person: `cd ~/brain && claude`, say yes to trusting
   the folder, choose the Claude subscription login. Claude prints a sign-in link: the person
   opens it on their computer, signs in with their own Claude account and reads you the code to
   paste back. Then `/exit`. (They can also do this step themselves later in T3 Code's terminal.)
4. `t3 connect`, once, on the same call. It prints a sign-in link and code: the person opens it
   on their computer and signs in with **their own** T3 account (never a shared one: everyone on
   that account can reach the server). Say yes to the restart; it ends with "T3 Connect is
   reachable", and the service brings the link back by itself after every reboot.
5. The person signs in at app.t3.codes (or the T3 Code app) with that account, picks this server
   and opens the brain project (if it isn't listed: Add project, `~/brain`). In a Claude thread
   they type "set me up"; from here it's the Mac session above, minus Time Machine and the brief.

### Afterwards

- **Kit updates:** the same as on a Mac: the assistant offers `brain update` at the start of a
  Claude chat. **T3 updates:** T3 offers them in its sidebar (Update), or run `t3 update --yes`
  over SSH. Claude Code updates itself.
- **Reports:** `brain report` writes the zip to `~/brain/reports/` on the server; fetch it with
  `scp alice@server:brain/reports/<file> .` rather than asking them to email it.
- **Devices:** a new one just signs in with their T3 account; revoke one in T3's Settings, Sharing
  & access. If they can't reach the server, `t3 connect status` there names the failing part.
- **Google** (first done on a server 17 Dec 2026): the admin makes the Desktop OAuth client in
  the company's Internal Google Cloud project (Google Auth Platform → Clients → Desktop app) and
  copies its JSON to `~/.config/gws/client_secret.json` on the server (file mode 600, folder 700).
  Then, in a brain chat in T3 Code, the person asks the assistant to run
  `brain google connect --client-file ~/.config/gws/client_secret.json` in the background and give
  them the sign-in link. (`connect` looks only in `~/Downloads` and `~/brain/inbox` unless it is
  given `--client-file`.) Google sends the sign-in back to the server's own `localhost`, so after
  they click Allow their browser shows "can't be reached". That's expected: they copy the whole
  address from the browser bar into the chat, and the assistant opens it on the server with
  `curl` to finish. `brain google status` should then show their account with nothing missing.
- **Keys** (later add-ons such as Slack): the person runs `brain secret set slack` in T3 Code's
  terminal; there is no pop-up on a server.
- **Memory protection** (optional): T3's `t3 service protect` makes T3 Code less likely to stop
  when agents fill the memory. It runs as the person and asks for sudo itself (it refuses
  `sudo t3 service protect`), and T3 v0.1.13 has no mode for a separate admin. So only where the
  person's account already has sudo: as them, `t3 service protect`, then `t3 service restart`.
  Leave this off for the kit's standard account. Never give the person sudo just to turn it on.
- **Not on Linux yet:** the daily schedule and its morning brief (`brain schedule` says so). The
  plan is a systemd user timer beside T3's service ([architecture.md](architecture.md),
  LaunchAgent).

## Support loop

1. The user runs `brain report` (or asks their assistant to) and emails you the zip.
2. Read `summary.txt`, `doctor.json`, `runs.jsonl` and the log tails. Reproduce the problem here.
3. Fix it with a regression test that fails before the fix.
4. Bump `kit/.kit/VERSION` (patch for fixes, minor for features).
5. `pytest`, then the same tests on Python 3.9 (the command is in the README under Development).
6. `python3 tools/build_release.py`
7. `gh release create vX.Y.Z dist/* --title "vX.Y.Z" --notes "<first line for the user>"`. Write
   the first line of the notes for the user: plain English, under 80 characters. The assistant
   sees it with the update notice at the start of a Claude chat, and the brief shows it after
   "Update available".
8. Their assistant offers the update at the start of a Claude chat (and in the brief, if it's
   on); they say yes. Ask them for a fresh `brain report` if you need to confirm.

## When the user is stuck

Work down this list. Go to the next step only when the one before hasn't solved it.

1. Their own assistant: "something's wrong" in a chat runs the troubleshoot skill and `brain doctor`.
2. A report: `brain report`, emailed to you (the support loop above).
3. A call with their screen shared. They type, you guide.
4. Last resort, a remote link, only when they are completely stuck and the steps above have
   failed. It lets an agent on your machine start threads on their Mac through T3 Code's
   linked environments. Agree it with them first, and set it up for that one problem:
   - On their Mac: **Settings → Labs**, turn on Linked environments. **Settings → Sharing &
     access**: turn on T3 Connect (or share the Mac with you over Tailscale), then create a
     pairing link and send you its address and code. The code works once: treat it like a
     password.
   - On yours: link with the least access that does the job (`approval-required` unless there
     is a reason for more; never `full-access`, which also opens their own threads, projects
     and settings).
   - When the problem is fixed, they revoke the link in **Settings → Sharing & access**. A
     link left alone ends after 30 days.

   Linked environments is a T3 Code beta, and this route has not been tried between two
   people's machines yet (see the dry-run checklist).

## Rollback

- **On the user's Mac:** a failed update restores its snapshot by itself. To undo a finished one:
  `brain rollback` (latest snapshot), `brain rollback --list`, `brain rollback --snapshot NAME`.
  The last three snapshots are kept.
- **Rolling back from 0.3.0:** a rollback restores the kit, not the user's files, so task files
  stay in the new layout, which 0.2.0 can't read. The originals are in
  `.kit/state/migrations/0002/`: copy them back over `tasks/` if the Mac must stay on 0.2.0.
- **On your side:** never delete or overwrite a published release. Ship a new patch release that
  reverts the change, so every Mac moves forward to a good version.

## What you can and can't see

- **You can see** only what the user sends you: the `brain report` zip. It holds versions, their
  settings, doctor results, the last 100 run lines and log tails, with emails, home folders, tokens
  and long keys replaced by placeholders.
- **You can't see** their brain files, mail, calendar, Drive, Slack, briefs, tasks, notes or keys.
  Nothing leaves their Mac unless they send it, and there is no remote access unless you both
  set up a link as a last resort (see "When the user is stuck"). While a link exists you can
  see the threads it started and what they report back. (Claude's Remote Control is off by
  default on Team plans; on any plan, leave it off unless you both want it.)
