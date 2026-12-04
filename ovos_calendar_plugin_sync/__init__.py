"""ovos-calendar-plugin-sync: your own calendars and lists on every device of yours.

Takes the place of ovos-PHAL-plugin-calendar's built-in ``my`` source and
keeps the same records with ovos-PHAL-plugin-sync's messages for skills:
``ovos.sync.set`` / ``ovos.sync.get`` in the namespace
``ovos-PHAL-plugin-calendar``, one value per calendar, event, list and item,
the newest change winning. A removed one stays as removed, so it doesn't
come back from a device that was offline. No server: the devices meet in
the storage sync was given.

The records are still kept in the source's own file, so it answers while
sync is away, and what was made before this plugin (or before sync came)
is given to sync when it answers.
"""
from __future__ import annotations

import time

from ovos_bus_client.message import Message
from ovos_phal_plugin_calendar.my import MySource, Records

NS = "ovos-PHAL-plugin-calendar"
PROBE_EVERY = 60                 # seconds between asks for sync while it doesn't answer


class SyncRecords(Records):
    def __init__(self, folder, bus, timeout: float = 2.0, on_keys=None):
        super().__init__(folder)
        self.bus = bus
        self.timeout = timeout
        self.on_keys = on_keys
        self.synced = False
        self.last_probe = 0.0
        if bus is not None:
            bus.on("ovos.sync.changed", self._sync_changed)

    def _send(self, key: str, value: dict) -> None:
        self.bus.emit(Message("ovos.sync.set", {"ns": NS, "key": key, "value": value}))

    def probe(self) -> bool:
        """Ask sync for the records; give it what is newer here. True when it answered."""
        if self.bus is None:
            return False
        self.last_probe = time.time()
        reply = self.bus.wait_for_response(Message("ovos.sync.get", {"ns": NS}),
                                           "ovos.sync.get.response", self.timeout)
        if reply is None or not isinstance(reply.data.get("values"), dict):
            return False
        theirs = {k: v for k, v in reply.data["values"].items() if isinstance(v, dict)}
        with self.lock:
            for key, mine in self.data.items():
                if mine.get("t", 0) > (theirs.get(key) or {}).get("t", 0):
                    self._send(key, mine)
                    theirs[key] = mine
            changed = self.replace(theirs)
            self.synced = True
        if changed and self.on_keys:
            self.on_keys(changed)
        return True

    def _sync_changed(self, message) -> None:
        if NS in (message.data.get("ns") or []):
            self.probe()

    def refresh(self) -> None:
        if not self.synced and time.time() - self.last_probe > PROBE_EVERY:
            self.probe()

    def stored(self, key: str, value: dict) -> None:
        if self.synced:
            self._send(key, value)
        else:
            self.refresh()


class SyncedMySource(MySource):
    name = "my"
    display_name = "Yours, on all your devices"

    def make_records(self) -> Records:
        return SyncRecords(self.state_dir, self.bus, float(self.config.get("sync_timeout", 2)),
                           self.keys_changed)
