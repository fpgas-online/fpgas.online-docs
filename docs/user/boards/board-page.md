---
type: reference
owner: documentation maintainers
reader: a visitor with a board's page open on welland.fpgas.online or ps1.fpgas.online
review: 2026-11-10
---

# The board page on welland and ps1

**Each part of a board's page on welland.fpgas.online and ps1.fpgas.online, and what it does.** The heading names the
board, and the links are the board's own. The rest is the same for every board type. The Tiny Tapeout boards on
tinytapeout.fpgas.online have their own page, with the Tiny Tapeout Commander in it.

```{figure} screenshots/welland-board-page.png
:alt: The page of the board acorn-holly: heading and boot check, upload, buttons, camera, terminal, status box, ssh commands, links

acorn-holly's page on welland, 12 Dec 2026, with the password hidden.
```

## The parts of the page on welland

| Part | What it does | What to know |
|---|---|---|
| The list page | `/fpgas/` on the site has a card for each board: its name, its type, when its boot check passed, and a camera thumbnail. "Use this board" opens the board's page. | A board is listed while its host has checked in lately and its check passed in this boot. Is yours not there? It is off, or its check failed: choose another. The Fomu EVT's card says that no design can be loaded onto it yet. |
| Heading | The board's name and type. Under it are the board's label number and the name of its host. | A board with no name of its own is called by its type, and by its serial number when its check read one. |
| Boot check | When the board's check passed, and the tests it passed. Each test links to what it does, and "The full results" to the whole report. | The host tests the board each time it starts ([what the check is](../../verify/checks.md#boot-check)). You can use the board without knowing the tests' names: a board on the list passed. |
| Terminal | A shell on the board's host, logged in as `pi`, with nothing to type to get in. | Each page has a shell of its own, on the same host. Another visitor may be using the same board at that moment. |
| reset ssh | Connects the terminal again. | The terminal also connects again by itself when the host's ssh server comes up. |
| Upload | A file chooser and an "upload" button. The file goes into `/home/pi/Uploads/` on the host, under its own name. | It does not load the file into the FPGA; a command in the terminal does that. A file of the same name is overwritten. A file can be up to 64 MB. |
| Camera | A live view of the board. | [The camera on a board](camera.md) says what it shows and how to watch it outside the page. |
| How to load your own design | The link under the buttons opens the steps for this type of board. | On a Fomu EVT the link says that no design can be loaded yet. |
| Reset | "Turn it off and on again: Reset" cuts the host's power and restores it. | [How to reset a board](reset.md). Everything written on the host is gone after it. |
| Check PoE | Writes the host's power state in the status box, for example `status: PoE on`. | It also runs once when the page opens. |
| Ping | Sends three pings to the host and writes each reply line in the status box. | |
| Status box | Shows the power state, the host's boot messages, the ping replies and the page's connection to the site. Every clock on the page is UTC. | The text field and "Send" post a message to everyone on this board's page. It appears there after the word `visitor:`. |
| reconnect, reset video player | Connect the status box again; reload the slower camera stream. | |
| Accessing directly | The `ssh` and `scp` commands for your own machine, and the camera's address, each with a button that copies it. | [How to reach a board with your own ssh client](../own-ssh-client.md). |
| Demos | Four buttons that type commands into the terminal. They run scripts from `~/Demos` and `~/ci/t1`. | Only on an Arty A7's page: the scripts are written for it. |
| Useful links | Links at the bottom of the page. | They are for the board on the page. |

Whatever you write on a host, uploads included, is gone after its next reset.

## Where ps1's page differs

ps1.fpgas.online runs an older version of the page.

| Part | On ps1 |
|---|---|
| The list page | Lists hosts by name, with no board name, type or check. The button is "Use this FPGA". |
| Heading | Names the host, not the board, and shows no boot check. |
| Demos, Useful links | The same on every board's page, and written for the Arty A7. |
| Camera | No low-latency view, only the slower stream, and no box saying when there is no picture. |
| Check PoE, Reset | Their answer goes to the browser's console, not to the status box. |
| Status box | Does not connect again by itself; use "reconnect". |
| Accessing directly | The login banner prints the password, not the page, and there are no copy buttons. |
