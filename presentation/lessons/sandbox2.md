# 💡 Sandbox Revisited

**Sandbox revisited.** Plugins and shared skills put other people's code on your machine, and the agent is only one of the programs that run as you. Box every command with `nono` and ask why it denied something.

----

## Attacks got cheap

Work that needed skilled attackers now runs on agents.

- **GTG-1002, Nov 2025:** agents ran 80-90 % of a state-backed spying campaign ([Anthropic](https://www.anthropic.com/news/disrupting-AI-espionage))
- **Mean time to exploit:** 63 days in 2018-19, 5 days in 2023 ([Mandiant](https://cloud.google.com/blog/topics/threat-intelligence/time-to-exploit-trends-2023))
- **M-Trends 2026:** -7 days, the exploit lands a week before the patch ([Google Cloud](https://cloud.google.com/blog/topics/threat-intelligence/ai-assisted-vulnerability-management))

----

## Box yourself too

The agent is one of many programs that run as you.

- `npm install`, `sbt update`, editor extensions: code you did not read, with your keys
- Shai-Hulud, Sept 2025: an npm worm stole credentials on install, no agent needed ([CISA](https://www.cisa.gov/news-events/alerts/2025/09/23/widespread-supply-chain-compromise-impacting-npm-ecosystem))
- **Agent:** its own box, as narrow as the task allows
- **You:** a box too, your shell included (`just sandbox`), wider if your work needs it

----

## Permissions

<img src="assets/images/turnoff-us-permission-issue.png" alt="a patient complains of lacking permissions and is referred to a support group called sudoers" class="comic">

<p class="credit">Daniel Stori · turnoff.us/geek/permission-issue · CC BY-NC-SA 4.0</p>

**Which of your daily commands run with all your permissions?**

----

## Box any command

```text
nono run --allow . -- ls ~
nono run --allow . --block-net -- curl https://example.com
nono run --allow . --allow-domain example.com -- curl https://example.com
nono run --dry-run -p nono-strict.json -- sbt test
```

- `--allow DIR` reads and writes, `--read DIR` only reads
- `--block-net` or `--allow-domain`: what may leave the machine
- `--dry-run`: print the capabilities, run nothing

----

## Ask why it was denied

```text
$ nono why --path ~/.aws/credentials --op read -p nono.json
DENIED
  Reason: sensitive_path
  Policy: group:deny_credentials

$ nono why --host github.com -p nono-strict.json
DENIED
  Reason: proxy_filtered
  Suggested fix: --allow-domain github.com
```

Inside the box, `nono why --self` asks the running sandbox. The agent can ask it too.

----

## Compare and audit

```text
nono profile diff nono.json nono-strict.json
nono audit list --today
```

- `profile diff`: strict drops the tool groups and `~/.claude`, adds a domain allowlist
- `audit list`: which sessions ran which command

----

## What does the agent see?

<img src="assets/images/xkcd-1200-authorization.png" alt="someone who steals my laptop can read my email and bank, but at least cannot install drivers without my permission" class="comic">

<p class="credit">xkcd 1200 "Authorization" · CC BY-NC 2.5 · xkcd.com/1200</p>

**What on your laptop can an agent read right now?**

----

## Beyond the laptop: GitOps

On the laptop the box keeps your keys from the agent. In production, it gets none:

- **Files are the interface:** knowledge and desired state live in Git
- **A reconciler converges:** makes the real world match each merged change (Argo CD, Flux)
- **Read-only access:** the reconciler writes to production; the agent only reads logs and metrics

---

## 🛠️ Sandbox Revisited

**nono basics.** Box the commands you run every day, then find out what the box stopped. Run everything inside `nix develop`.

```text
nono run --allow . -- CMD
```

1. **Run:** `ls ~`, `env`, `curl https://example.com`: what got through?
2. **Network:** add `--block-net`, then `--allow-domain example.com`
3. **Why:** ask `nono why` about one denial

----

## 🛠️ A Claude Profile

**Box Claude Code.**

```text
git clone https://github.com/HivemindTechnologies/nono-profiles
cd nono-profiles
nix develop
claude-nono --dangerously-skip-permissions
```

1. Must fail: `ls /home/$USER/.ssh`, `touch /home/$USER/.bashrc` (macOS: `/Users`)
2. Must work: `git status`, `touch /tmp/x`
3. Read `claude/claude.profile.json`: what would your project not need?

----

## 🛠️ A Cursor Profile

**Box Cursor.**

```text
git clone https://github.com/HivemindTechnologies/nono-profiles
cd nono-profiles
nix develop
cursor-nono
```

1. Must fail: `ls /home/$USER/.ssh`, `touch /home/$USER/.bashrc` (macOS: `/Users`)
2. Must work: `git status`, `touch /tmp/x`
3. Read `cursor/cursor.profile.json`: what would your project not need?
