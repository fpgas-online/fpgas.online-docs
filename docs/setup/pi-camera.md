# The camera on a Pi host

**You want to know how a fleet Pi's camera reaches the board's page, to fix or change a feed.**

## Camera

`fpgas-cam.service` runs `/usr/local/bin/fpgas-gst-libcam.sh` on every host
that has a camera, restarting always. The script builds one GStreamer pipeline:
`libcamerasrc` at 6 fps, a `clockoverlay`, then H.264 — `v4l2h264enc` where the
hardware encoder exists, `x264enc` where it does not, which on the Pi 5 means
software. It publishes to `rtmp://<default gateway>/pib/<short hostname>`,
finding the gateway from `ip -json route show default` rather than from a
configured variable.

The gateway's `cam/stream-server` role runs nginx-rtmp, which repackages the
stream as HLS under `/live`, served with `Cache-Control: no-cache` because a
cached live playlist is stale by definition. The board pages embed that
playlist, and each one also offers the direct URL for a desktop player:

```console
$ vlc https://<site>/live/pi<N>.m3u8
```

Latency is a deliberate trade. nginx-rtmp can only cut an HLS fragment at a
keyframe, so the GOP length is the floor on fragment length, and the player
starts three fragments behind the newest. A 60-frame GOP at 6 fps meant 10-second
fragments and about 40 seconds glass-to-glass, measured 2026-08-30; one keyframe
per second plus a 900 ms server fragment brings that to roughly 5 seconds.

Which hosts have cameras is a site fact, not a platform one. At Welland the
Arty, Fomu, Tiny Tapeout and Acorn hosts all carry an ov5647 and publish a feed — see
the per-board tables on the [Welland page](../sites/welland-boards.md).
At PS1 the Arty hosts are the ones with cameras and no compute blade has one
([PS1 hosts and boards](../sites/ps1-boards.md)).
