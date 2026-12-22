# kasm-extension-update

Keeps the DWMP extension in the Kasm browser current. ungoogled-chromium does
not update extensions, so this runs before each start of `kasmvnc@chromium`.
The container restarts that service every night at 00:00, so a release is
active within a day. To apply one now: `systemctl restart kasmvnc@chromium`.

## Install (in the browser container)

```bash
install -D -m 755 update.py /opt/dwmp-extension/update.py
install -D -m 644 dwmp-extension.conf \
  /etc/systemd/system/kasmvnc@chromium.service.d/dwmp-extension.conf
systemctl daemon-reload
```

Logs: `journalctl -u kasmvnc@chromium`.
