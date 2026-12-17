---
type: explanation
owner: documentation maintainers
reader: a visitor who opens a board's web terminal or uses ssh and finds tmux and other people's windows
review: 2027-03-17
---

# The shared terminal on a board's Pi

**When you log in to a board's Pi on a terminal, over ssh or in the board page's web terminal, you land in a tmux session that everyone on that board shares.** Each login gets a window of its own, and every other window is there too. This page says what you can see and do in it, how to leave, and how to get a shell of your own instead. It does not cover how to log in ([your own ssh client](own-ssh-client.md)) or how the site sets it up (the [admin side](#for-whoever-runs-a-site)).

## What you see when you join

You get a new window with a prompt. For 15 seconds the line at the bottom says:

```text
Shared session: everybody on this board sees this window. Leave: Ctrl-b d. Help: window h. Own shell: ssh -t ... plain
```

```{figure} screenshots/shared-terminal-join.png
:alt: A board page's web terminal: the Pi's login text, a prompt, and the shared-session line at the bottom

A board page's web terminal just after it has joined, 17 Dec 2026.
```

Then that line is the green status line, which lists the windows: `0:h- 1:bash 2:bash*`, for example. Window `h` is the help, and the window marked `*` is the one you are in. Every other `bash` window is somebody else's, often from a visitor who has gone.

## Who sees what

Everybody who is logged in to that board sees every window and can type in every one of them. A window stays after its owner has left, with whatever was on its screen.

**Never type or show a password or a token in the terminal.** The next visitor can read it, and so can the person at the next window.

## Moving between windows

tmux takes commands after a prefix key: press Ctrl-b, release it, then press the next key. Ctrl-a works as the prefix too.

| Keys | What happens |
|---|---|
| Ctrl-b, then n | the next window |
| Ctrl-b, then w | a list of every window, to choose from |
| Ctrl-b, then c | a new window |
| Ctrl-b, then 0 | window `h`, the help |

Window `h` says `Pane is dead` under the help text. That is how it is meant to be: the program that printed the help has ended. Press Ctrl-b, then n, to leave it.

## Leaving

To leave, press Ctrl-b, then d, or close your terminal. In the web terminal, closing the board's page is the same. Either ends your login. Your window and the programs in it stay as they were.

`exit` does not end your login. It closes your window only, and you then see another window, which can be somebody else's.

## What stays after you leave

Your window and the programs running in it stay until the Pi restarts, and the next visitor to that board finds them. To leave nothing behind, type `exit` in your window before you leave; then press Ctrl-b, then d.

Window `h` stays too: it keeps the session there for the next login. A Reset on the board's page restarts the Pi, and everything in the session is gone.

## A shell of your own

To get a shell that nobody else sees, add `-t` and `plain` to your ssh command:

```console
$ ssh -t -p <port> pi@<site> plain
```

Take the port and the site from the board's page, as in [your own ssh client](own-ssh-client.md). `-t` gives you a prompt; without it there is nothing to type into. `plain` gives a login shell, with the usual `PATH`. `exit` ends it, and nothing is left behind.

The web terminal always joins the session: for a shell of your own, use ssh.

## What is outside the session

| You run | You get |
|---|---|
| `ssh -t -p <port> pi@<site> plain` | a shell of your own |
| `ssh -p <port> pi@<site> <command>` | the command, in no session |
| `ssh -p <port> pi@<site> < script` | the script, in no session |
| `scp`, `sftp`, `rsync` | the copy, in no session |
| `ssh` from a terminal the Pi does not know, such as kitty, foot, wezterm or ghostty | a message, and a plain bash |

For the last row, the message names the way in: give a terminal type the Pi knows.

```console
$ TERM=xterm-256color ssh -p <port> pi@<site>
```

## No other way in

The Pi has no login on its serial port or on a screen: ssh and the web terminal are the only ways to log in.

## For whoever runs a site

[What a login gets](https://github.com/fpgas-online/fpgas.online-infra/blob/794f3d3a60772b2ea138440432ea542bf6876b51/docs/pi.md#what-a-login-gets) in the infra repository's Pi page names the files that do this and how they reach a Pi. The files are in [fpgas.online-setup-pi](https://github.com/fpgas-online/fpgas.online-setup-pi/tree/main/onpi/tmux).
