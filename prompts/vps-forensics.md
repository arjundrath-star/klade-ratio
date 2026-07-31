# One-shot: VPS post-reinstall forensics (read-only)

Run this in a Claude Code session **on the VPS**. It answers two questions: what
was lost when the machine was reinstalled, and why background agents stopped.

It changes nothing. Nothing in it restarts, reinstalls, or deletes. Read the
report it produces before letting any session act on the findings.

## Background (established Jul 31, 2026)

The Windows workstation failed host-key verification against `srv1398696` after
six weeks unused. Verified through Hostinger's browser console, out of band:

- `/etc/ssh/ssh_host_ed25519_key.pub` on the server matches the fingerprint the
  client was shown (`SHA256:3GB8sVv2KAIJIXZKpbNpaBKIGaO+P4s3z1Lfv3QQXhk`), so
  the host answering is genuinely this server. No man-in-the-middle.
- Tailscale SSH is enabled (`RunSSH: true`) and serves the system OpenSSH host
  key rather than a key of its own.
- Current boot: `2026-07-07 10:45:57`. Host key created `2026-07-07 10:46` —
  seconds after first boot, the signature of a fresh OS install.
- The machine has not rebooted since. Anything created after Jul 7 is intact.
- `arjundrath-star/klade-ratio` history begins Jul 20, thirteen days after the
  reinstall, so no klade work was lost. Other workloads on the box are unaudited.

Resolution on the client was `ssh-keygen -R srv1398696` plus the same for
`100.96.212.88`, then reconnect and accept the current key.

## The prompt

```
You are investigating a VPS (Hostinger, hostname srv1398696) for a non-technical
owner. Evidence so far: the current boot began 2026-07-07 10:45:57 and
/etc/ssh/ssh_host_ed25519_key was created 2026-07-07 10:46, which suggests a
fresh OS install that morning. Today is 2026-07-31.

HARD CONSTRAINTS — violating these is worse than failing the task:
- READ-ONLY. Do not start, stop, restart, enable, disable, install, remove,
  delete, move, or edit ANYTHING. No systemctl restart, no apt, no rm, no
  config edits, no pkill, no chmod. Investigate and report only.
- NEVER print the contents or value of any API key, token, password, .env
  file, or private key. Report only that a file exists, its size, and its
  modification date.
- Quote actual command output as evidence for every claim. If something is
  undeterminable, say "undetermined" — do not guess or infer.

Answer these six questions in order.

1. WHEN WAS THIS DISK CREATED?
   sudo tune2fs -l $(findmnt -no SOURCE /) | grep -i created
   (if that fails, the filesystem may be xfs: sudo xfs_info /)
   head -3 /var/log/cloud-init.log
   ls -la /var/log/dpkg.log*
   zcat -f $(ls -tr /var/log/dpkg.log* | head -1) | head -3
   Verdict: was the OS installed on 2026-07-07, or does this disk predate it?

2. DID ANYTHING SURVIVE FROM BEFORE JULY 7?
   sudo find /home /root /opt /srv /var/www -xdev -type f ! -newermt '2026-07-07' \
     -printf '%T+ %p\n' 2>/dev/null | sort | head -40
   List any user files older than July 7. If there are none, the disk was wiped
   and nothing from before July 7 survives.

3. HAS ANYTHING HAPPENED SINCE JULY 7?
   journalctl --list-boots
   last -x reboot | head -20
   df -h
   sudo journalctl -k --since '2026-07-07' | grep -iE 'oom|killed process|no space left' | tail -30
   Verdict: any reboots, reinstalls, out-of-memory kills, or full-disk events
   since July 7?

4. WHAT IS RUNNING AND WHAT HAS STOPPED?
   systemctl list-units --state=failed --no-pager
   systemctl list-timers --all --no-pager
   systemctl --user list-units --state=failed --no-pager
   loginctl show-user $USER -p Linger
   tmux ls 2>&1
   crontab -l 2>&1
   command -v docker >/dev/null && docker ps -a
   command -v pm2 >/dev/null && pm2 list
   ps aux --sort=-%mem | head -20
   Note: if Linger=no, any background service started under this user account
   is killed on logout. Flag that prominently if so.

5. HERMES AGENTS — the owner reports these stopped working.
   Do not assume how they are set up. Discover it:
   sudo find / -xdev -maxdepth 6 -iname '*hermes*' 2>/dev/null | head -40
   systemctl list-units --all --no-pager | grep -i hermes
   For whatever you find: report its last-modified time, whether the process is
   running, and the last 40 lines of its log. Establish WHEN it last worked and
   WHAT the first error was. That timestamp is the most important output of
   this whole investigation.

6. WHAT ELSE LIVES HERE?
   ls -la /home /root
   ls -lt ~ | head -25
   for d in /home/*/; do echo "$d"; sudo du -sh "$d" 2>/dev/null; done
   Inventory what business work is on this machine besides klade-ratio, with
   dates. Flag anything not backed by a git remote — run `git -C <dir> remote -v`
   on every directory containing a .git folder and say which have no remote.

DELIVERABLE: a plain-language report, one short section per question, each
ending in a one-line verdict. Then a final section: "What was lost" and "Why
Hermes stopped", each stating your confidence and the evidence behind it.
Recommend fixes but DO NOT APPLY THEM.
```

## Reading the report

- **Question 2 is the loss question.** No user files older than Jul 7 means the
  disk was wiped and nothing from before survives. Files that predate it mean
  the reinstall was partial or the disk is older than assumed.
- **Question 4, `Linger=no`** is the most common cause of background agents
  dying silently on a VPS: services started under a user account are killed when
  that account's last session ends. Six weeks of connecting only from the Mac
  makes this a live candidate.
- **Question 5's timestamp** dates the failure. Compare it against Jul 7. A stop
  well after the reinstall has nothing to do with it.
- **Question 6's remote check** is the durable finding: any working directory
  without a git remote exists only on this disk, and the next reinstall takes it.

## Host key changes are expected

Rebuilding this VPS regenerates its SSH identity, and every client that
connected before will refuse to connect after. That warning is the mechanism
working. Verify the new fingerprint through the Hostinger browser console —
`ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` — never over the SSH
connection being questioned, then clear the stale client entry with
`ssh-keygen -R <host>`.
