# kasm-extension-update

Keeps the DWMP extension in the Kasm browser current. ungoogled-chromium does
not update extensions, so this checks every hour and restarts
`kasmvnc@chromium` when there is a new release. It also runs before each start
of the service. The restart closes whatever is open in that browser.

## Install (in the browser container)

```bash
install -D -m 755 update.py /opt/dwmp-extension/update.py
install -D -m 644 dwmp-extension.conf \
  /etc/systemd/system/kasmvnc@chromium.service.d/dwmp-extension.conf
install -m 644 dwmp-extension.service dwmp-extension.timer /etc/systemd/system/
systemctl daemon-reload && systemctl enable --now dwmp-extension.timer
```

Logs: `journalctl -u dwmp-extension -u kasmvnc@chromium`.
