# Linux for a paper stock-market desk

**Goal:** Open a real Ubuntu shell from Windows, share a file in both directions, deploy a tiny HAL quote service, and find the process, port, memory and logs behind its response. The quote is invented. The lab needs no broker account.

**Where to type:** Sections 1–2 label Windows PowerShell and Ubuntu Bash explicitly. From section 3 onward, use Bash inside the VM. Use your ordinary login unless a command includes `sudo`.

## 1. Choose a Linux environment

| Option | How it works | When to use it |
|---|---|---|
| Multipass | A hypervisor runs an Ubuntu guest with its own kernel, users, processes and virtual disk. You choose vCPUs, memory and disk. The host supplies the physical resources and schedules the vCPUs. | A small server-like lab you can stop and restart. This guide uses it. |
| WSL 2 | Windows runs a Linux kernel in a managed lightweight VM. Installed Linux distributions use that environment. | Fast Windows/Linux terminal work. In PowerShell use `wsl --install -d Ubuntu`, then `wsl -d Ubuntu`. Windows C: normally appears at `/mnt/c`; Explorer can open `\\wsl.localhost\Ubuntu\home`. |
| VirtualBox | Create a VM, attach an Ubuntu ISO, allocate CPU/RAM/disk, and install the guest. Guest Additions support shared folders. | You want the full installer, desktop GUI, snapshots or custom virtual networks. |

### Windows PowerShell · launch Ubuntu

Install Canonical Multipass and enable the virtualization backend supported by your Windows edition. Start with modest resources and leave memory and disk available for Windows.

```powershell
multipass version
multipass find
multipass launch 24.04 --name stock-lab -c 2 -m 2G -d 12G
multipass list
multipass info stock-lab
multipass shell stock-lab
```

`-c` sets the virtual CPU count, `-m` the guest memory, and `-d` the virtual disk size. Run `launch` once per VM name. For later sessions use `multipass start stock-lab` and `multipass shell stock-lab`. Inside Bash, `whoami` usually prints `ubuntu`; `cd ~ && pwd` then prints `/home/ubuntu`. Type `exit` to return to PowerShell. To run just one guest command from Windows, use `multipass exec stock-lab -- nproc`.

## 2. Share a folder both ways

**Windows PowerShell** — create a dedicated folder in your profile. On Windows, Multipass disables privileged mounts by default. Enabling this setting allows the Multipass service to mount host directories. Share only the lab folder.

```powershell
$share = Join-Path $HOME 'fde-stock-share'
New-Item -ItemType Directory -Force -Path $share | Out-Null
Set-Content -Encoding ascii -Path (Join-Path $share 'from-windows.txt') -Value 'HAL,4200'
multipass get local.privileged-mounts
multipass set local.privileged-mounts=true
multipass mount "$share" stock-lab:/home/ubuntu/share
multipass info stock-lab
multipass shell stock-lab
```

**Ubuntu Bash** — read the Windows file and write a reply.

```bash
cd ~/share
pwd
cat from-windows.txt
printf 'Ubuntu received HAL\n' > from-linux.txt
exit
```

**Windows PowerShell** — read the reply from the original directory, then re-enter Ubuntu.

```powershell
Get-Content (Join-Path $share 'from-linux.txt')
multipass shell stock-lab
```

Both paths lead to the same files. A deletion on one side affects the other. Practice Linux ownership on the guest's own disk under `~/fde`; host-backed mounts can translate permissions differently.

## 3. Paths, hidden files and the shell

| Path | What lives there |
|---|---|
| `/` | Top of the filesystem. All absolute paths start here. |
| `~`, `/home/ubuntu`, `/root` | Current user's home, the Ubuntu user's home, and the root user's home respectively. |
| `/etc` | System and application configuration, including system service definitions. |
| `/var/log`, `/var/lib` | Logs and persistent application state respectively. Some services write logs to the systemd journal. |
| `/tmp` | Temporary scratch space. Files may be cleared automatically. |
| `/usr/bin` | Common installed executable programs. Try `command -v python3`. |
| `/opt` | Optional add-on application software. An EC2 vendor tool might install here; kernel modules typically live under `/lib/modules/$(uname -r)`. Package contents determine the actual location. |

```bash
cd /                         # Absolute path
cd ~                         # Your home directory
mkdir -p ~/fde/stockmarket/{data,downloads,logs,bin}
cd ~/fde/stockmarket
touch data/watchlist.txt
printf 'HAL\nINFY\nTCS\n' > data/watchlist.txt
ls -la                       # Include dotfiles, owners and permissions
ls -ltr data                 # Long listing, oldest modification first
find . -maxdepth 2 -type f -print
cd ..                        # Parent
cd -                         # Previous working directory
```

Bash requires a space after `cd`: use `cd ~/share`. Linux names are normally case-sensitive: `HAL.csv` and `hal.csv` are different files. Quote paths containing spaces.

### Shell variables, environment and startup files

```bash
SYMBOL=HAL                   # Shell variable
echo "$SYMBOL"
export SYMBOL                # Child processes now inherit it
bash -c 'echo "$SYMBOL"'
printenv HOME
echo "$PATH"                 # Colon-separated directories searched for programs
env | grep '^SYMBOL='        # Inspect just the variable you need
```

| File or scope | Purpose |
|---|---|
| Current shell | An assignment lasts until the shell exits. Export controls inheritance by child processes. |
| `~/.bashrc` | Personal interactive Bash settings. Example line: `export MARKET_REGION=IN`. Apply trusted edits with `source ~/.bashrc`. |
| `/etc/environment` | System-wide login environment on Ubuntu. Use simple `NAME=value` entries; log in again to see changes. |
| Project `.env` | Application-specific settings. A program or launcher must explicitly load it. Keep secrets out of Git. |
| Project `.gitignore` | Git ignore patterns for untracked files. Example lines: `.env`, `*.log`. Already tracked files remain tracked. |
| systemd service | Has its own environment. Use `Environment=` or an explicit `EnvironmentFile=` in the unit when needed. |

## 4. Users, groups and permissions

```bash
whoami
id
groups
getent passwd ubuntu          # Login record: name, UID, GID, home, shell...
getent group ubuntu           # Group database record; id shows effective memberships
sudo -l                       # Which commands may this account run via sudo?
```

`sudo` runs an authorized command as another user, usually root. In this VM, create a separate service user and group **once**:

```bash
sudo groupadd marketdesk
sudo adduser --disabled-password --gecos '' fde-stock-market
sudo usermod -aG marketdesk fde-stock-market
id fde-stock-market
```

The syntax for adding an **administrator** is `sudo usermod -aG sudo USERNAME`. Substitute the intended human login. Keep the service user unprivileged. Lowercase `-a` appends; uppercase `-G` specifies supplementary groups. Omitting `-a` can replace existing memberships. A fresh login picks up changes.

### Read a permission string

`-rwxr-x---` means **regular file · owner rwx · group r-x · others ---**. A leading `d` means directory; lowercase **`l`** means symbolic link. After the mode, `ls -l` lists link count, owner, group, size, time and name.

| Bit | File | Directory |
|---|---|---|
| r = 4 | Read contents | List names |
| w = 2 | Change contents | Create/remove entries with execute permission |
| x = 1 | Execute program/script | Traverse or access entries by name |

```bash
cd ~/fde/stockmarket
printf '#!/usr/bin/env bash\nprintf "HAL paper desk ready\\n"\n' > bin/status
chmod u+x bin/status
./bin/status
chmod 640 data/watchlist.txt   # Owner read/write, group read, others none
ln -sfn data/watchlist.txt watchlist-link
ls -l bin/status data/watchlist.txt watchlist-link
sudo install -d -m 0750 -o root -g marketdesk /opt/fde-stock-market
sudo install -m 0640 data/watchlist.txt /opt/fde-stock-market/watchlist.txt
sudo chown root:marketdesk /opt/fde-stock-market/watchlist.txt
sudo -u fde-stock-market cat /opt/fde-stock-market/watchlist.txt
```

When access fails, inspect all parent directories with `namei -l /opt/fde-stock-market/watchlist.txt`. A readable file still needs traversable parent directories.

## 5. Install software and download a file

```bash
sudo apt update                # Refresh available package lists
apt list --upgradable          # Preview installed packages with newer versions
sudo apt install python3 curl iproute2 procps psmisc htop
python3 --version
command -v python3
dpkg -L psmisc | grep '/pstree$'
cd ~/fde/stockmarket/downloads
curl --fail --location --show-error --output example.html https://example.com/
ls -lh example.html
file example.html
sha256sum example.html
```

`apt update` refreshes metadata. `apt install PACKAGE` installs that package and required dependencies. To upgrade an already-installed Python package from Ubuntu's repositories use `sudo apt install --only-upgrade python3`. For downloads, compare the computed digest to a trusted publisher's digest when available. This example downloads a page without executing it.

## 6. Deploy a local paper quote with systemd

Serve one static JSON file on **guest loopback**. The service runs as the account from section 4. This minimal Python HTTP server is for the VM lab.

```bash
printf '%s\n' '{"symbol":"HAL","price_inr":4200,"source":"paper"}' |
  sudo tee /opt/fde-stock-market/quote.json >/dev/null
sudo chown root:marketdesk /opt/fde-stock-market/quote.json
sudo chmod 0640 /opt/fde-stock-market/quote.json

sudo tee /etc/systemd/system/fde-quotes.service >/dev/null <<'UNIT'
[Unit]
Description=Paper stock quote lab

[Service]
User=fde-stock-market
WorkingDirectory=/opt/fde-stock-market
ExecStart=/usr/bin/python3 -m http.server 8765 --bind 127.0.0.1
Restart=on-failure
NoNewPrivileges=true

[Install]
WantedBy=multi-user.target
UNIT

sudo systemctl daemon-reload
sudo systemctl enable --now fde-quotes.service
systemctl status fde-quotes.service --no-pager
curl --fail http://127.0.0.1:8765/quote.json
sudo journalctl -u fde-quotes.service -n 20 --no-pager
```

Expected response: `{"symbol":"HAL","price_inr":4200,"source":"paper"}`. A changed JSON file is available on the next request. After changing the unit itself, run `sudo systemctl daemon-reload` then `sudo systemctl restart fde-quotes`. From Windows you can also run `multipass exec stock-lab -- curl -fsS http://127.0.0.1:8765/quote.json`.

## 7. Find processes, parents, ports and resource use

```bash
echo $$                       # PID of this Bash shell
ps -p "$$" -o pid,ppid,user,stat,tty,time,cmd
ps ux                         # BSD-style view of your user's processes
ps aux                        # System-wide, including processes without terminals
ps -ef                        # Full-format system-wide view; includes PPID
ps -ef | grep '[h]ttp.server' # Filter command text without matching grep itself
pgrep -af 'http[.]server'
pstree -p "$$"                # Children below this shell, with PIDs
pstree -sp "$$"               # Include the chain of parents
```

**Read a row:** PID identifies a process; PPID identifies its parent. USER owns it. STAT includes `R` running/runnable or `S` sleeping. TTY is the controlling terminal (`?` for none). TIME is cumulative CPU time; CMD is the command. Use `ps -p "$$" -o ...` when selecting one PID. Searching for the text `aux` searches command lines rather than selecting processes.

```bash
ip -br address                # Interface names and addresses
ip route                      # Routing table and default gateway
getent hosts example.com      # Test name resolution
sudo ss -tulnp                # TCP, UDP, listening, numeric, process
sudo ss -ltnp 'sport = :22'   # Exact SSH listener port; empty if none
sudo ss -ltnp 'sport = :8765' # The paper quote service
ss -tn                        # Established TCP sockets (numeric)
```

In `ss`, read **Local Address:Port** first. `127.0.0.1:8765` is reachable inside the VM. For an established TCP connection, **Recv-Q** is unread received bytes and **Send-Q** is sent bytes awaiting acknowledgement. For a TCP listener, the two columns describe the current and maximum accept backlog. To use the older `netstat -tulnp`, install Ubuntu's **`net-tools`** package: `sudo apt install net-tools`.

```bash
free -h
df -h /
du -sh ~/fde/stockmarket
top                           # Interactive; press q to leave
htop                          # Interactive; F6 sort, F10 or q to leave
```

In `free -h`, **available** estimates RAM usable by new workloads without swapping. **buff/cache** includes filesystem buffers and cache; some can be reclaimed. Low **free** alone is normal. `df` reports filesystem space, while `du` measures the files beneath a path.

## 8. Background jobs, nohup and clean shutdown

```bash
cd ~/fde/stockmarket
sleep 5 &
job_pid=$!                    # Last background job PID; $$ is the shell PID
jobs -l
ps -p "$job_pid" -o pid,ppid,stat,cmd
wait "$job_pid"

nohup bash -c 'for n in 1 2 3; do echo "HAL paper tick $n"; sleep 1; done' \
  > logs/replay.log 2>&1 < /dev/null &
replay_pid=$!
wait "$replay_pid"            # Optional: stay here until the three ticks finish
cat logs/replay.log
```

`&` returns control to the shell. `nohup` makes the process ignore hangup; explicit redirection sends stdout and stderr to your chosen file. When stdout is a terminal and you omit redirection, GNU nohup normally appends to `nohup.out` in the current directory (or your home if necessary). Use `tail -f logs/replay.log` to follow output and Ctrl+C to leave the viewer. For a long-running service that needs restart and boot behavior, use the systemd unit from section 6.

**Finish the lab** in Ubuntu: `sudo systemctl disable --now fde-quotes`, then `exit`. In Windows PowerShell: `multipass umount stock-lab:/home/ubuntu/share` and `multipass stop stock-lab`. The VM disk remains available for your next session.

## Quick incident drill

| Symptom | First check | What to decide |
|---|---|---|
| “No such file” | `pwd; ls -la` | Correct directory, exact case, existing mount? |
| “Permission denied” | `id; namei -l /opt/fde-stock-market/quote.json` | Which owner/group bit or parent directory blocks this user? |
| “Connection refused” | `ss -ltn 'sport = :8765'` | Is anything listening inside this VM? |
| HTTP 404 | `systemctl cat fde-quotes; ls -l /opt/fde-stock-market` | Does the requested name exist in the service's working directory? |
| Service keeps restarting | `sudo journalctl -u fde-quotes -n 30 --no-pager` | Read the first startup error before restarting again. |
| VM feels slow | `free -h; df -h /; uptime`, then `top` | Is the limiting resource memory, disk space or CPU? |

**Checkpoint:** From Windows, start the VM, enter Bash, fetch the HAL JSON, identify its listening PID, name its Linux user, and show the matching access-log entry.

### References

[Multipass launch](https://canonical.com/multipass/docs/latest/reference/command-line-interface/launch/) · [Mount](https://canonical.com/multipass/docs/latest/reference/command-line-interface/mount/) · [Privileged mounts on Windows](https://canonical.com/multipass/docs/latest/reference/settings/local-privileged-mounts/) · [WSL architecture](https://learn.microsoft.com/en-us/windows/wsl/compare-versions) · [VirtualBox documentation](https://www.virtualbox.org/wiki/Documentation) · [Ubuntu Server documentation](https://documentation.ubuntu.com/server/)

## 9. Control a job from the terminal

In an **interactive Bash shell** inside Ubuntu, start a harmless practice job:

```bash
sleep 300 &
practice_pid=$!
jobs
jobs -l
```

Suppose `jobs -l` shows `[1]+  2841 Running  sleep 300 &`. **1 is the shell job number; 2841 is the process ID (PID).** Substitute the job number shown in your terminal. An interactive shell tracks its own jobs; a pipeline can contain several PIDs.

| Try in the same terminal | What happens |
|---|---|
| `fg %1` | Bring job 1 to the foreground. |
| Press **Ctrl+Z** | Suspend the foreground job. Bash gives you the prompt back. |
| `jobs -l` | Look for **Stopped** and the job's PID. |
| `bg %1` | Resume the stopped job in the background. |
| `fg %1`, then **Ctrl+C** | Bring it forward again and interrupt it. |
| `jobs` | Check whether any jobs remain. |

Use `%1` with `fg` or `bg`. Use a PID with `kill`, for example `kill -TERM "$practice_pid"` while that practice process is still running. Ctrl+C and Ctrl+Z address the terminal's foreground **process group**.

## 10. Signals: reload, interrupt, pause or terminate

These numbers are common on Ubuntu x86-64. Prefer names in scripts and run `kill -l` to see the local mapping.

| Number | Signal | Purpose and usual behavior |
|---:|---|---|
| 1 | SIGHUP | Terminal hangup. Default action is termination. Some services install a handler to reload configuration. |
| 2 | SIGINT | Interactive interrupt, usually Ctrl+C. Python normally raises `KeyboardInterrupt`; a program can install a different handler. |
| 9 | SIGKILL | Kernel-enforced termination. The process cannot catch it or run application cleanup. |
| 15 | SIGTERM | Request termination. This is the default for `kill PID`. A cooperating program can finish work and clean up. |
| 18 | SIGCONT | Resume a stopped process. |
| 19 | SIGSTOP | Suspend a process unconditionally. |
| 20 | SIGTSTP | Terminal stop, usually Ctrl+Z. The process can handle this signal. |

**Which signal for the quote worker?** Use HUP to reread its settings, INT to interrupt it from the keyboard, and TERM for a normal shutdown. Graceful cleanup depends on what the program implements. A signal number alone does not guarantee it.

### Run a Python worker and watch its response

Run the following in Ubuntu Bash. It creates a dedicated practice directory and writes a worker whose only activity is logging a paper ticker. Run one worker at a time in this directory.

```bash
mkdir -p ~/fde/stockmarket/signal-lab
cd ~/fde/stockmarket/signal-lab
printf 'HAL\n' > symbol.txt
cat > worker.py <<'PY'
import signal
import time
from pathlib import Path

stopping = False
reload_requested = False


def request_stop(signum, frame):
    global stopping
    stopping = True


def request_reload(signum, frame):
    global reload_requested
    reload_requested = True


def read_symbol():
    return Path("symbol.txt").read_text().strip()


signal.signal(signal.SIGINT, request_stop)
signal.signal(signal.SIGTERM, request_stop)
signal.signal(signal.SIGHUP, request_reload)

symbol = read_symbol()
print(f"READY {symbol}", flush=True)
try:
    while not stopping:
        if reload_requested:
            reload_requested = False
            symbol = read_symbol()
            print(f"RELOADED {symbol}", flush=True)
        time.sleep(0.1)
finally:
    print(f"CLEANUP {symbol}", flush=True)
PY
python3 -u worker.py > application.log 2>&1 &
worker_pid=$!
```

1. Run `cat application.log`. Wait until you see **READY HAL** so the signal handlers are installed.
2. Run `printf 'INFY\n' > symbol.txt`, then `kill -HUP "$worker_pid"`. Read the log again until **RELOADED INFY** appears. The PID stays the same.
3. Run `kill -TERM "$worker_pid"`, then `wait "$worker_pid"` and `cat application.log`. **CLEANUP INFY** shows that the loop exited through `finally`.
4. To try INT, run `python3 -u worker.py` in the foreground. After **READY**, press **Ctrl+C** and look for **CLEANUP**.
5. To see forced termination, start a **fresh practice worker** with `python3 -u worker.py > forced.log 2>&1 &`, immediately save `worker_pid=$!`, and wait for **READY** in `forced.log`. Run `kill -9 "$worker_pid"`, then `wait "$worker_pid"`. Bash normally reports status 137 (128 + 9); `cat forced.log` contains **READY** without **CLEANUP**. Target only the PID you just launched.

## 11. Where input, output and errors go

| Descriptor | Name | Typical use |
|---:|---|---|
| 0 | stdin | Input to read |
| 1 | stdout | Normal results |
| 2 | stderr | Diagnostics and errors |

```bash
cd ~/fde/stockmarket/signal-lab
# Append both streams to the log. Capture stdout first, then point stderr there.
{ echo "HAL tick accepted"; echo "Feed delayed" >&2; } >> application.log 2>&1
cat application.log
# Discard normal output; keep errors visible.
ls symbol.txt >/dev/null
# No keyboard input: reading /dev/null immediately returns end-of-file.
wc -c </dev/null
```

`>` truncates a file; `>>` appends. Bash applies redirects left to right. In `command >file 2>&1`, both streams go to the file. In `command 2>&1 >file`, stderr keeps the original stdout destination. Writing to `/dev/null` discards data; reading from it returns EOF.

## 12. Automate a quote check with Bash and a trusted .env

A shell script can accept settings, check inputs, call a service and return an exit status. This example uses the loopback quote service from section 6. If you stopped it, run `sudo systemctl start fde-quotes` first.

**Create the settings.** In the signal-lab directory, run `nano .env`, enter the two lines below, then press Ctrl+O, Enter, Ctrl+X. Use these demo values for the lab.

```sh
QUOTE_URL=http://127.0.0.1:8765/quote.json
MARKET_SYMBOL=HAL
```

**Try the variables in Bash:**

```bash
set -a                       # Automatically export subsequent assignments
source ./.env                # A space separates the command and the filename
set +a                       # End automatic export; existing exports remain
printenv MARKET_SYMBOL
unset MARKET_SYMBOL QUOTE_URL
```

Sourcing executes shell code in the current shell. Load only files you control. Keep real secrets out of the repository and restrict a private settings file with `chmod 600 .env`.

**Create the automation:**

```bash
cd ~/fde/stockmarket/signal-lab
cat > check-quote.sh <<'BASH'
#!/usr/bin/env bash
set -eu
cd -- "$(dirname -- "$0")"    # Works even when cron starts elsewhere.
set -a
source ./.env
set +a
: "${QUOTE_URL:?Set QUOTE_URL in .env}"
: "${MARKET_SYMBOL:?Set MARKET_SYMBOL in .env}"

if curl --fail --silent --show-error --max-time 5 --output /dev/null "$QUOTE_URL"; then
    printf '%s %s endpoint reachable\n' "$(date -Is)" "$MARKET_SYMBOL"
else
    printf '%s %s endpoint check failed\n' "$(date -Is)" "$MARKET_SYMBOL" >&2
    exit 1
fi
BASH
chmod u+x check-quote.sh
./check-quote.sh
echo "$?"                    # 0 means success; the failure branch returns 1
```

This checks HTTP availability. It does not validate the price or its freshness. To schedule it on the lab VM, use `crontab -e` as your regular user and add the line below. It assumes the Multipass login is `ubuntu` and cron is running. Check with `systemctl is-active cron`.

```cron
*/5 * * * * /home/ubuntu/fde/stockmarket/signal-lab/check-quote.sh >> /home/ubuntu/fde/stockmarket/signal-lab/check.log 2>&1
```

Use `crontab -l` to verify the entry and `tail -n 10 ~/fde/stockmarket/signal-lab/check.log` after the next five-minute boundary. Remove that one entry with `crontab -e` when finished.

**Checkpoint:** Suspend and resume a job, reload a running worker without changing its PID, explain why TERM produced a cleanup line, and show where a scheduled check writes its errors.
