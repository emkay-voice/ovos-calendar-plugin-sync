from datetime import datetime
from zoneinfo import ZoneInfo

from ovos_bus_client.message import Message

from conftest import FakeBus, FakeSync
from ovos_calendar_plugin_sync import NS, PROBE_EVERY, SyncedMySource

CPH = ZoneInfo("Europe/Copenhagen")
CHANGED = Message("ovos.sync.changed", {"ns": [NS]})


def day(y, m, d, h=0):
    return datetime(y, m, d, h, tzinfo=CPH).isoformat()


def two_devices(plugin, tmp_path):
    values = {}                                   # one storage, as sync's is
    out = []
    for name in ("bedroom", "work"):
        b = FakeBus()
        FakeSync(b, values)
        out.append((b, plugin(folder=tmp_path / name, on_bus=b)))
    return out, values


def test_it_takes_the_place_of_the_built_in_source(plugin, bus):
    p = plugin()
    assert isinstance(p.manager.sources["my"], SyncedMySource)
    srcs = {s["name"]: s for s in bus.ask("ovos.calendar.sources.get")["sources"]}
    assert not srcs["my"]["built_in"]


def test_yours_follow_you_to_your_other_devices(plugin, tmp_path):
    ((bed, _), (work, _)), _ = two_devices(plugin, tmp_path)
    bed.ask("ovos.lists.add", {"title": "Indkøb"})
    bed.ask("ovos.lists.item.add", {"list": "indkøb", "text": "mælk"})
    bed.ask("ovos.calendar.event.add", {"title": "Hent Sonia", "start": day(2026, 12, 4, 17)})
    work.emit(CHANGED)                            # sync tells the work PC something changed
    assert work.all("ovos.lists.changed") and work.all("ovos.calendar.changed")
    assert [i["text"] for i in work.ask("ovos.lists.items.get", {"list": "indkøb"})["items"]] == ["mælk"]
    got = work.ask("ovos.calendar.events.get", {"start": day(2026, 12, 4), "end": day(2026, 12, 5)})
    assert [e["title"] for e in got["events"]] == ["Hent Sonia"]


def test_a_removed_one_does_not_come_back(plugin, tmp_path):
    ((bed, _), (work, _)), _ = two_devices(plugin, tmp_path)
    bed.ask("ovos.lists.add", {"title": "Indkøb"})
    bed.ask("ovos.lists.item.add", {"list": "indkøb", "text": "mælk"})
    work.emit(CHANGED)
    bed.ask("ovos.lists.item.remove", {"list": "indkøb", "text": "mælk"})
    work.emit(CHANGED)
    assert work.ask("ovos.lists.items.get", {"list": "indkøb"})["items"] == []


def test_what_was_made_before_sync_is_given_to_it(plugin, bus, tmp_path):
    p = plugin()                                  # sync doesn't answer yet
    bus.ask("ovos.lists.add", {"title": "Indkøb"})
    bus.ask("ovos.lists.item.add", {"list": "indkøb", "text": "mælk"})
    sync = FakeSync(bus)
    p.manager.sources["my"].records.last_probe -= PROBE_EVERY + 1
    assert [i["text"] for i in bus.ask("ovos.lists.items.get", {"list": "indkøb"})["items"]] == ["mælk"]
    assert any(k.startswith("item/") and v["text"] == "mælk" for k, v in sync.values[NS].items())
