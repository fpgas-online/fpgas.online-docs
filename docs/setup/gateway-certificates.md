# Certificates and the web at welland

**You are changing how welland's web names reach tweed, or renewing or adding a TLS certificate there, and
want to avoid breaking IPv6 clients.** From fpgas.online-infra main, read 2026-10-07: the `site` role's
`tasks/certbot.yml` and `tasks/nginx.yml`, and `docs/superpowers/runbooks/2026-08-23-tweed-web-deploy.md`.


Tweed has no public IPv4 address. The site's upstream gateway, which is managed
separately and is not part of fpgas.online, is the public IPv4 edge: its nginx
reverse-proxies port 80 to tweed and passes port 443 through by SNI, so **tweed
terminates TLS itself** with its own Let's Encrypt certificates, obtained by the
webroot method — the HTTP-01 challenges arrive through the upstream gateway's
`/.well-known/` passthrough. The names it routes to tweed come from tweed's
alias entry in
the site's network sheet: `welland.fpgas.online`, `*.welland.fpgas.online` and
`welland.fpgas.mithis.com`. `tinytapeout.fpgas.online` is a CNAME to
`welland.fpgas.online` and had to be added to that alias list, and the upstream
gateway's nginx redeployed, before its certificate could be issued at all.
Tweed is also reachable directly over IPv6 (`2404:e80:a137:2100::1`), which is
how operators get to it from outside the site.

:::{warning}
Three rules keep certbot away from the nginx configuration:

- Obtain certificates with `certbot certonly --webroot` only. Never
  `certbot --nginx`.
- Never install `python3-certbot-nginx`. The plugin is the thing that rewrites
  nginx config, and nothing on the host should be able to.
- Repoint any certificate lineage that was created by the old `--nginx` path at
  the webroot authenticator. Renewal otherwise runs the nginx installer again
  and undoes the Ansible-owned vhost.
:::

The reason is a two-stage failure. `certbot --nginx` does not merely fetch a
certificate: it rewrites the nginx server blocks, copying the `listen`
directives it finds in the port-80 block into the HTTPS block it generates. The
port-80 template had its IPv6 line commented out, so certbot emitted an
IPv4-only `listen 443 ssl` for `welland.fpgas.online`. That was invisible while
nothing else listened on `[::]:443` — IPv6 clients were refused and fell back to
IPv4. When the `ttsite` role added the first `listen [::]:443 ssl` on the box on
2026-08-23, its vhost became the only, and therefore default, server on that
socket, and every IPv6 client asking for `welland.fpgas.online` was handed the
`tinytapeout.fpgas.online` certificate and dropped the connection. It was fixed
on 2026-08-30 by moving to the webroot method with the vhost rendered and owned
by Ansible.

Tweed runs the snap build of certbot, whose renewal configurations an older
Debian package cannot read, so the role installs Debian's `certbot` only when no
`/usr/bin/certbot` already exists.
