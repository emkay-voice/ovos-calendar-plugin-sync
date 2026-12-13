# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-calendar-plugin-sync/main/icon.png' card_color='#5C6BC0' width='50' height='50' style='vertical-align:bottom'/> ovos-calendar-plugin-sync

Your own calendars, schedules and lists on every device of yours. Installed
next to [ovos-PHAL-plugin-calendar](https://github.com/emkay-voice/ovos-PHAL-plugin-calendar),
it takes the place of the built-in `my` source (which keeps them on the one
device) and keeps them with
[ovos-PHAL-plugin-sync](https://github.com/emkay-voice/ovos-PHAL-plugin-sync)
– the work PC knows what the bedroom was told, with no server in between.

```
pip install ovos-calendar-plugin-sync
```

- One value per calendar, event, list and item (`ovos.sync.set` /
  `ovos.sync.get`, namespace `ovos-PHAL-plugin-calendar`); the newest change
  wins.
- A removed one stays as removed, so it doesn't come back from a device that
  was offline.
- Kept in a file here too: it answers while sync is away, and what was made
  before – with the built-in source, or before sync came – is given to sync
  when it answers.

In [Emkay](https://github.com/emkay-voice/emkay) ovos-PHAL-plugin-sync is
*My Emkay*. Meant for any OpenVoiceOS with ovos-PHAL-plugin-sync.

## Questions and ideas

Ask, share an idea or show what you made in [Smart home](https://github.com/orgs/emkay-voice/discussions/categories/smart-home) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-calendar-plugin-sync/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained
by Andreas Lorensen.
