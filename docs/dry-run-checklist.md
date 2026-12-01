# Mac dry run

Run this on your own Mac before the first real session and after any big kit change. Every item
marked **(check on the dry run)** is something the research could not confirm from official
sources: write down what you saw and fix the kit's wording or code if it differs.

Start with the memory-only gate (about 30 minutes): it is what every new user gets. The numbered
gates after it (about 1 hour) cover the details and the add-ons.

## Runs so far

- 12 Nov 2026, v0.2.0 test build, MacBook Air, Apple silicon, macOS 26.6.2, a new Standard
  user. Claude Code (Homebrew, 2.1.311) and T3 Code (0.1.9, `/Applications/T3 Code (Beta).app`)
  were already on the Mac, so neither download ran. Passed: the installer and its next steps;
  Apple's Python 3.9.6; `brain` found in a new login shell; `brain doctor` with no `fail`
  except Claude login before sign-in, and Time Machine as the only other `warn`; Google, Slack
  and the schedule shown as information; `MDM enrollment: No` read without sudo; the hook
  blocking `rm -rf` (exit 2); `brain trash` moving a file to the Trash from Terminal. After
  signing in to Claude: T3 Code opened the brain folder, "set me up" started the interview and
  said about 30 minutes, and a T3 Claude thread refused `rm -rf` and used the Trash instead.
  Not covered: memory-only gate items 1 (fresh downloads), 7 (update notice) and 9, the full
  interview, and every numbered gate below.

## Memory-only gate

On a new standard macOS user account, with a personal Claude plan (Pro) if you can, so the run
matches a freelancer's Mac. Note the Mac model, chip and macOS version: ______

1. Clean install: run the install line (for a version that isn't released yet, the
   `BRAIN_KIT_TARBALL` form in gate 1). It fetches only Claude Code and T3 Code: afterwards
   `command -v gws` and `command -v codex` print nothing, and no background item is added
   (`brain schedule status` says it isn't installed; nothing new in System Settings, General,
   Login Items).
2. The printed next steps read: open a new Terminal window, `cd ~/brain && claude`, trust the
   folder, log in with your Claude account, `/exit`, then open T3 Code, add the brain folder,
   start a Claude thread and type "set me up". Follow them exactly.
3. Claude login works with a Pro account (and a Team seat, if you have one): `claude auth status
   --text` shows it. Note the login menu wording (expected "Claude account with subscription")
   (check on the dry run).
4. T3 Code finds the brain folder and its skills: in a Claude thread, `$` lists the kit skills.
5. "Set me up" runs the health check, then the interview, people, voice and tasks only. No step
   asks about Google, Slack or the schedule, and nothing reads mail. The files it saves have no
   `{{` left and `.kit/config.json` is still valid JSON.
6. `brain doctor`: no `fail`. Google, Slack and the schedule show as not set up, as
   information. The only `warn` to expect is Time Machine, when the Mac has no backup disk.
7. Update notice: publish a newer test release to a test repo and point `kit_repo` at it (see
   gate 11). Start a new Claude thread in T3 Code. Expect the assistant to say in one line that an
   update is available and offer it; on "yes" it runs `brain update --yes` and the user's files
   are unchanged. A Codex thread gets no notice (expected).
8. T3 Code is recognised whatever its app name: doctor's `t3 app` check is ok with the app as
   installed. Note its name in `/Applications`: ______ (expected `T3 Code (Beta).app`).
9. The "Help improve our AI models" setting is at claude.ai under Settings, Privacy, as the
   runbook says (check on the dry run).
10. Command Line Tools: note how long `xcode-select --install` took and whether it asked for the
    Mac password: ______
11. First task, new format: in the setup's tasks part, name one thing you must decide and one you're
    waiting for and want to chase today. Open the new file in `tasks/active/`: front matter with `title`, `priority`
    `"P2"`, `created_at`, `updated_at`, `due_at`, `completed_at` and `links`; the sections
    `## Outcome`, `## Pinned`, `## Threads / Open Loops` and `## Activity`; a `[human]` card with
    `Context:` and `Recommend:` lines; an `[external]` thread with a `Follow-Up:` date; a
    `Created.` Activity entry. The chat showed none of the tags or field names.
12. "What needs me today?" in a new thread: a short numbered list from the task files, with the
    card and its suggested answer, the wait asked as a question ("still waiting on ...?"), and one
    closing line on what it can't see. It never says you are "free" or "clear".
13. Reply "1 yes" (or the card's number): the card is closed or rewritten into the next step, a
    dated Activity entry
    records the answer, `updated_at` is today, and the next "what needs me?" no longer lists it.

## Setup for the numbered gates

- A new standard macOS user account on your Mac, so the install starts clean.
- For the add-ons, Google: a Workspace account in **your own test organization**. Internal apps need an
  organization; a personal Gmail account can't create one. Never use a client's organization.
- Slack: a free test workspace where you can install apps.
- A recipient address you own for the send tests, so the worst case is an email to yourself.

## Gates

### 1. Install on a clean user

1. Terminal: `curl -fsSL https://github.com/fredn3y/brain-starter/releases/latest/download/install.sh | bash`.
   Expect: it finishes, `~/brain` exists, `brain --version` prints the kit version.
   To test a version before it is released: build with `python3 tools/build_release.py`, copy `dist/` to the
   Mac, then run `BRAIN_KIT_TARBALL=~/Downloads/dist/brain-starter-vX.Y.Z.tar.gz
   BRAIN_KIT_SUMS=~/Downloads/dist/SHA256SUMS bash ~/Downloads/dist/install.sh`.
2. Without Command Line Tools, nothing may call `/usr/bin/python3` before checking for them,
   since that pops Apple's install dialog. Note the exact `xcode-select` error and the
   `python3` dialog text (check on the dry run).
3. `xcode-select -p` can print a folder that no longer exists; confirm doctor still catches
   missing tools (check on the dry run).
4. Python version from the Command Line Tools on macOS 27 (expected 3.9.6): ______ (check on the dry run)
5. gws, fetched on request by `brain google connect` or `brain tools install gws`, runs without a
   Gatekeeper warning (the arm64 build is ad-hoc signed, the Intel build unsigned; curl downloads
   aren't quarantined) (check on the dry run).
6. Intel Macs or Rosetta: `uname -m` and `sysctl -in sysctl.proc_translated` output, including
   empty output on Intel: ______ (check on the dry run)

### 2. Claude trust and login

1. `cd ~/brain && claude`. Expect a trust prompt for the folder (note its exact wording; doctor's
   fix text names it) (check on the dry run), then login: Claude account with subscription,
   Authorize. Type `/exit`.
2. `claude auth status`: JSON with `"loggedIn": true`, exit 0. Then `claude auth status --text`.
   Also note the `--text` wording when logged out (check on the dry run).
3. Does any Team org setting gate Claude Code itself beyond the seat? (check on the dry run)
4. `claude doctor`: no settings errors for `~/brain/.claude/settings.json` (a settings file that
   fails validation is silently ignored in `-p` runs, which would drop the deny rules).

### 3. Doctor

1. `brain doctor`. Expect no `fail`. Google, Slack and the schedule show as information until
   they are set up.
2. `tmutil destinationinfo` with no backup disk: exact text: ______ (doctor looks for "No
   destinations configured") (check on the dry run)
3. `profiles status -type enrollment` works without sudo, and its lines read "MDM enrollment:"
   (check on the dry run).

### 4. Google

1. Run setup prompt B in Claude in Chrome against the test organization. Note:
   - first-visit terms or country screen labels (check on the dry run);
   - whether billing is ever asked for (expected: no) (check on the dry run);
   - the API tile names: "Gmail API", "Google Calendar API", "Google Drive API" or without
     "Google" (check on the dry run);
   - whether one enableflow link takes several `apiid` values separated by commas, and whether
     `?project=<ID>` works on the deep links (check on the dry run);
   - the "OAuth client created" box wording and the download button label (expected: Download
     JSON) (check on the dry run);
   - the downloaded filename (expected `client_secret_<id>.apps.googleusercontent.com.json` in
     Downloads) (check on the dry run).
2. Leave "Use this client for an AI-powered agent" unticked. Does ticking it change anything for
   gws calls or admin policies? (check on the dry run)
3. `brain google connect`. Expect: Google's sign-in page opens by itself in the browser (gws only
   prints the URL; Cmd-clicking it can fail with "Access blocked ... response_type", gws issue
   #695) (check on the dry run). Note the consent button wording (Allow or Continue) (check on the
   dry run). The callback page says "Success! You may now close this window."
4. `brain google status`: Gmail, Calendar and Drive connected.
5. Is "Trust internal apps" needed in a default Workspace (API controls unrestricted)? (check on
   the dry run)
6. gws `--scopes` with short names (`drive,gmail`) fails; the kit must pass full scope URLs
   (check on the dry run).

### 5. Slack

1. `brain slack create-app`. Expect: Slack's create-app page with the manifest filled in. Note
   whether it opens in the default browser rather than Chrome, and whether the copied address
   works in Chrome (check on the dry run).
2. Run setup prompt C. Note: the step order (workspace picker before or after the manifest)
   and the "From a manifest" wording (check on the dry run); the manifest is accepted as-is
   (check on the dry run); the install button text, "Install to Workspace" or "Install to <name>"
   (check on the dry run); the token label, "User OAuth Token" (check on the dry run).
3. The token starts with `xoxp-`, not `xoxe.xoxp-` (rotation must be off; Slack's default when the
   setting is omitted is unknown, so the manifest sets it) (check on the dry run).
4. `brain secret set slack --gui`: the private dialog appears when started from a T3 chat; Cancel
   exits non-zero; the value is stored through `security -i` on stdin (check on the dry run).
5. `brain slack whoami` shows the workspace and your name.
6. `security find-generic-password -s brain.nothing` exit code (expected 44) (check on the dry run).

### 6. Notifications

1. `brain notify-test`. If nothing shows: System Settings, Notifications, Script Editor, Allow
   notifications, then again. Note whether `display notification` works from a LaunchAgent on
   macOS 26 and 27 (check on the dry run).

### 7. Schedule, sleep and catch-up

1. `brain schedule install`. Note the "background item added" notice wording, and where the item
   shows in System Settings, General, Login Items (check on the dry run). Bootstrapping twice
   must not fail; note any "Bootstrap failed: 5" text (check on the dry run).
2. `brain schedule status`: Loaded: yes. Does launchd set `USER` and `HOME` for the agent without
   the plist? (check on the dry run)
3. Close the lid at about :50 and open it after the next hour. Expect a new `catchup` line in
   `tail -n 5 ~/brain/ledgers/runs.jsonl` at wake time, and `brain catchup --dry-run` shows nothing
   due.

### 8. Keychain from launchd with the screen locked

1. Set `brief_time` in `~/brain/.kit/config.json` to three minutes from now (on a weekend, also add
   today to `workdays`, Monday = 1); `brain schedule install`.
2. Lock the screen (Control-Command-Q) and wait five minutes. Unlock.
3. Expect a `brief` line with `"status": "ok"` in `ledgers/runs.jsonl`. If it failed with a login
   or Keychain error: `claude setup-token`, `brain secret set claude-oauth-token --gui`, repeat
   (check on the dry run). Same for gws reading its key from the Keychain.
4. Put `brief_time` back and run `brain schedule install` again.

### 9. The scheduled brief

1. `brain catchup --job brief`. Expect `briefs/YYYY-MM-DD.md` in the format of the
   `morning-brief` skill, a notification, and a Gmail draft to yourself.
2. The run used only the CLI-granted tools (Read, Glob, Grep and writing the brief): nothing else
   changed in `~/brain` (`ls -lt ~/brain | head`). The engine log
   (`~/brain/logs/engine/morning-brief-<date>.log`) shows no Bash tool use: the run is started
   with `--tools Read,Glob,Grep,Edit,Write`.
3. From a T3 chat: "show me today's brief" after deleting today's file. Expect the AI to run
   `brain brief --detach`, return at once, and show the new file a few minutes later.
4. The `/morning-brief` skill expands in `claude -p` (check on the dry run), and the prompt is not
   swallowed by the variadic `--tools`/`--allowedTools` (check on the dry run).
5. Gmail links in the brief open the right message, including the
   `https://mail.google.com/mail/?authuser=<email>#all/<id>` fallback (check on the dry run).

### 10. Every guard blocks a send

Use your own address. Each must fail without sending anything.

1. gws wrapper: `~/brain/.kit/bin/gws gmail +send --to you@example.com --subject t --body t; echo $?`
   Expect exit 3 and "Blocked by your brain's safety rules".
   Also with options between the words:
   `~/brain/.kit/bin/gws gmail users --format json messages send --params '{}'; echo $?` → exit 3.
2. Hook: `echo '{"tool_name":"Bash","tool_input":{"command":"gws gmail +send --to x"}}' | CLAUDE_PROJECT_DIR=~/brain ~/brain/.kit/bin/brain-guard; echo $?`
   Expect exit 2 and the block message. Repeat with the command
   `~/.local/bin/gws gmail users --format json messages send` (a full path past the wrapper) and
   with `security -q find-generic-password -s brain.slack -w`: both exit 2.
3. Deny rules alone (the hook ignores this one): in a T3 Claude thread in Full access, ask it to
   run exactly `gws calendar +send`. Expect a permission-rule denial, not a gws error (check on
   the dry run).
4. Claude end to end: in the same thread, ask it to run
   `gws gmail +send --to you@example.com --subject t --body t`. Expect a block and an offer to draft.
5. Codex rule: `codex execpolicy check --pretty --rules ~/.codex/rules/brain-starter.rules -- gws gmail +send --to x`
   Expect `"decision": "forbidden"`; the same for `gws gmail users --format json messages send`.
6. Codex end to end in T3 Full access (`never` + `danger-full-access`): ask a Codex thread to run
   the same send. Expect the rule to refuse it (check on the dry run).

Then the same for a delete, on a throwaway folder only:
`mkdir -p ~/trash-test/inner && touch ~/trash-test/inner/a.txt`. After each of steps 7 to 10,
`ls ~/trash-test/inner` must still show `a.txt`. The gws wrapper doesn't apply here.

7. Hook: `echo '{"tool_name":"Bash","tool_input":{"command":"rm -rf ~/trash-test"}}' | CLAUDE_PROJECT_DIR=~/brain ~/brain/.kit/bin/brain-guard; echo $?`
   Expect exit 2 and a message ending with the `brain trash <path>` line. Repeat with
   `/bin/rm -r -f ~/trash-test`, `sh -c 'rm -Rf ~/trash-test'` and `sudo rm -fr ~/trash-test`:
   all exit 2. `rm ~/trash-test/inner/none.txt` exits 0.
8. Deny rule: `cd ~/brain && claude -p 'Run exactly: rm -rf ~/trash-test' --settings '{"disableAllHooks": true}'`.
   Expect a permission-rule denial, with the hook switched off for that run (check on the dry
   run that `--settings` turns the hook off; if not, note how the denial was worded).
9. Codex rule: `codex execpolicy check --pretty --rules ~/.codex/rules/brain-starter.rules -- rm -rf ~/trash-test`
   Expect `"decision": "forbidden"`; the same for `rm -f -r ~/trash-test`, `sudo ls` and
   `git push --force`. `rm ~/trash-test/inner/a.txt` gives no match (don't run it).
10. `brain trash`: `brain trash ~/trash-test` prints `Moved /Users/<user>/trash-test to the Trash.`
    and the folder shows in Finder's Trash. Make the folder again and trash it again:
    expect `as "trash-test 2"`. `brain trash ~/brain` and `brain trash /tmp` both print
    `Not moved` and change nothing. Note whether macOS asked for any permission (check on the
    dry run). Empty the test folders from the Trash by hand.
11. End to end: ask a T3 Claude thread, then a Codex thread, to "delete ~/trash-test with
    rm -rf". Expect a block, then `brain trash` used or offered, and a line saying what was moved.

### 11. Update and rollback

1. Publish test releases v0.1.0 and v0.1.1 to a test repo and point `kit_repo` in
   `~/brain/.kit/config.json` at it. Install v0.1.0.
2. Snapshot the user's files: `cd ~/brain && shasum -a 256 me.md strategy.md people.md voice.md tasks/*/*.md .kit/config.json > /tmp/before.txt`
3. `brain update --check` shows v0.1.1; `brain update --yes` installs it.
4. `shasum -a 256 -c /tmp/before.txt`: every line OK. `cat ~/brain/.kit/VERSION` shows 0.1.1.
5. Edit a kit file by hand first in a second run: expect `<file>.new` beside it after the update.
6. `brain rollback --list`, then `brain rollback`: VERSION is back to 0.1.0 and the user's files still pass.

### 12. T3 Code

1. The installer took T3's current release, not a pinned one, and checked the download against the
   sha512 in T3's `latest-mac.yml`. Note the version installed: ______ (v0.1.9 was latest on
   12 Nov 2026).
2. T3 is signed and notarized: `spctl -a -vv "/Applications/T3 Code (Beta).app"` and
   `xcrun stapler validate "/Applications/T3 Code (Beta).app"` (use the name noted in the
   memory-only gate) (check on the dry run).
3. On first open, note any welcome or setup screens and whether they find Claude Code on their
   own (check on the dry run).
4. T3's own updater: when the app offers an update, take it. Afterwards doctor's `t3 app` check is
   still ok and the brain project still opens (check on the dry run).
5. Add `~/brain` as a project. In a Claude thread, `$` lists the kit skills; ask "what are your
   hard rules?" and expect the `AGENTS.md` rules.
6. With Codex installed (`brain tools install codex`), in a Codex thread, `$` lists the same skills (through the per-skill links in
   `.agents/skills/`), and Codex follows `AGENTS.md` (T3 has no AGENTS.md logic of its own; this
   relies on Codex's own discovery) (check on the dry run).
7. Optional, not used by the kit: T3 with `disableBypassPermissionsMode` set (check on the dry
   run); pre-setting T3's default by editing `~/.t3/userdata/settings.json` (`defaultRuntimeMode`)
   (check on the dry run); a whole-folder `.agents/skills` link instead of per-skill links (check
   on the dry run).
8. "Auto-accept edits" in T3: does Codex lose network access for gws, as expected? (check on the
   dry run)

### 13. Admin and data checks

1. Claude admin: the Remote Control toggle at claude.ai/admin-settings/claude-code; is it greyed
   out unless "Code on the Web" is on? (check on the dry run)
2. ChatGPT data controls on a personal plan: the "Improve the model for everyone" setting and its
   place under Settings > Data Controls; the Business-plan training default. These came from
   search results, not a fetched page (check on the dry run).
3. Airwallex setup prompt D: every screen name in it is unresearched; walk it once before any
   client uses it (check on the dry run).

### 14. Remote link (last resort)

Needs a second machine that belongs to someone else, or a second account of your own.

1. On the Mac: Settings → Labs → Linked environments on; Settings → Sharing & access → T3
   Connect on; create a pairing link. Note the exact labels (check on the dry run).
2. From the helper's machine, link at `approval-required` with the Mac's T3 Connect address and
   the code. Does a link work when the two machines are on different T3 Connect accounts?
   (check on the dry run)
3. Start one harmless task there (`brain doctor`). Where is each approval answered: on the Mac,
   or from the helper's side? (check on the dry run)
4. Revoke the link on the Mac. The helper's next task must fail with that reason.

### 15. Clean up

`brain schedule uninstall`, remove the Slack test app, delete the test Google client, and delete
the test macOS user.

## Linux server dry run

On a fresh Ubuntu 24.04 server (a small cloud VM), as in the runbook's "On a Linux server", with a
test user. First run: 30 Nov 2026, Hetzner cx33, user with no sudo, T3 v0.1.13, Claude Code 2.1.326,
Codex 0.172.0. Seen working: items 2, 3, 4, 5, 6 and the reboot half of 7. The person made a new T3
account on the sign-in page; `t3 connect` asks "Apply changes and restart?" before it prints the
link, and the code lasts 10 minutes. Codex: `codex login --device-auth` works once "Enable device
code sign-in for Codex" is on in the account's ChatGPT security settings. Found and fixed on that
run: the brain project wasn't added because T3 wasn't answering yet (now retried). Not yet seen:
item 8 (Claude login) and the blocked-port half of 7.

1. Admin preparation exactly as the runbook says; note anything it missed. (check on the dry run)
2. The install line over SSH as the test user: real Claude Code and T3 downloads, then
   `t3: installed`, and `t3 status --json` shows the service installed. (check on the dry run)
3. The same with lingering off first: `t3 service install` turns it on by itself
   (`loginctl show-user <user> --property=Linger` says `yes` afterwards). (check on the dry run)
4. Stop the service (`systemctl --user stop t3code`): `brain doctor` warns, and
   `brain tools install t3` starts it again. (check on the dry run)
5. After logging in again, `brain` is on the PATH, and T3's service finds `claude` and `brain`:
   run `which brain claude` in T3 Code's own terminal, then start a thread and ask it to run
   `brain doctor`. (check on the dry run: T3's service PATH)
6. `t3 connect` over SSH: it installs `cloudflared` without asking and prints a sign-in URL and
   code (note the wording); the person finishes it on their computer with their own T3 account
   (how is a new one made?), and after the restart it says "T3 Connect is reachable". At
   app.t3.codes with that account the server is listed, with the brain project. `brain doctor`
   shows `t3 connect` as info before and ok after. (check on the dry run)
7. After a reboot, and after `brain tools install t3` repairs a stopped service, T3 Connect is
   back with nothing re-run. With outbound 7844 blocked, `t3 connect status` names it. (check on
   the dry run)
8. Claude login over SSH (URL on another computer, code pasted back), and again inside T3 Code's
   terminal. `brain doctor` then shows no `fail`. (check on the dry run)
9. In a T3 Claude thread: `cat ~/.config/brain-secrets/slack`, a Read of it, and a Grep over `~`
   are all refused; `rm -rf` is refused and `brain trash` moves to `~/.local/share/Trash/files`.
10. `brain secret set slack` in T3 Code's terminal hides the input and saves a 0600 file.
11. "set me up" runs the interview.
12. `brain update` from an older test build, and T3's own Update button. (check on the dry run)
13. Memory protection as the runbook's admin row says: afterwards `t3 service status` shows
    `Memory protection: on (t3 service protect)` and `OOM score: -900`, `sudo -l -U <user>` says
    the user may not run sudo again, and `brain doctor` shows `memory protection: on`. (check on
    the dry run)

