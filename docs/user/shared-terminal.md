---
type: explanation
owner: documentation maintainers
reader: a visitor who opens a board's web terminal or uses ssh and finds tmux and other people's windows
review: 2027-03-17
---

# The shared terminal on a board's Pi

**When you log in to a board's Pi on a terminal, over ssh or in the board page's web terminal, you land in a tmux session that everyone on that board shares.** Each login gets a window of its own, and every other window is there too. This is how infra's description of the Pi has it, and it has not yet been seen on a Pi. This page says what you can see and do in it, how to leave, and how to get a plain shell instead. It does not cover how to log in ([your own ssh client](own-ssh-client.md)) or how the site sets it up (the [admin side](#for-whoever-runs-a-site)).

## Who sees what

Everybody who is logged in to that board sees every window and can type in every one of them. A window stays visible after its owner has left, with whatever was on its screen.

**Never type or show a password or a token in the terminal.** The next visitor can read it, and so can the person at the next window.

## Moving between windows

The status line at the bottom lists the windows. tmux takes commands after a prefix key: press Ctrl-b, release it, then press the next key. Ctrl-a works as the prefix too.

| Keys | What happens |
|---|---|
| Ctrl-b, then n | the next window |
| Ctrl-b, then w | a list of every window, to choose from |
| Ctrl-b, then c | a new window |

## Leaving

To leave, press Ctrl-b, then d, or close your terminal. Either ends your ssh login. Your window and the programs in it stay as they were.

`exit` does not end your login. It closes your window only, and you then see another window, which can be somebody else's. If a window says `Pane is dead`, press Ctrl-b, then c, for a new one.

## What stays after you leave

Windows and the programs running in them stay until the Pi restarts. The next visitor to that board finds them. A Reset on the board's page restarts the Pi, and everything in the session is gone.

## A plain shell

To get a shell that is not in the session, ask for a login shell that runs a plain bash. The login shell gives the usual `PATH`:

```console
$ ssh -t pi@<host> bash -lc bash
```

Take `<host>` and the port from the board's page, as in [your own ssh client](own-ssh-client.md).

## What is outside the session

| You run | You get |
|---|---|
| `ssh pi@<host> <command>` | the command, in no session |
| `ssh pi@<host> < script` | the script, in no session |
| `scp`, `sftp`, `rsync` | the copy, in no session |
| `ssh` from a terminal the Pi does not know, such as kitty, foot, wezterm or ghostty | a message, and a plain bash |

For the last row, name a terminal the Pi knows to join the session:

```console
$ TERM=xterm-256color ssh pi@<host>
```

## The serial console

A login on the Pi's serial console has no ssh connection. Whether it joins the session depends on its terminal type. This has not been checked on a Pi.

## For whoever runs a site

[What a login gets](https://github.com/fpgas-online/fpgas.online-infra/blob/794f3d3a60772b2ea138440432ea542bf6876b51/docs/pi.md#what-a-login-gets) in the infra repository's Pi page names the files that do this and how they reach a Pi. The files are in [fpgas.online-setup-pi](https://github.com/fpgas-online/fpgas.online-setup-pi/tree/main/onpi/tmux).
