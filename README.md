# Ijosin Deck

Free, offline worship presentation for churches: hymns and song lyrics, Bible verses, pictures and video on a second screen, with a stage view and a phone remote over local Wi-Fi.

Created by Justice Ellis Eyo.

## What's different from FreeShow

Ijosin Deck (formerly Ijosin; Ijosin is now the name of the family of apps) is based on [FreeShow](https://github.com/ChurchApps/FreeShow) by ChurchApps (version 1.6.8), free software under the GNU GPL v3. Ijosin is released under the same licence (see LICENSE). Changes:

- Ijosin name, logo and charcoal and gold colour scheme, in the app and its phone remote and stage pages
- Nine Bibles that work offline, shipped with the app: KJV, ASV, WEB, Berean Standard Bible, Revised Version 1885, Darby (public domain), and the Biblica® Open Yoruba, Igbo and Hausa Contemporary Bibles (CC BY-SA 4.0, from eBible.org). See `bibles/BIBLE-LICENCES.txt`.
- Yoruba, Igbo and Hausa Bibles show book names in their own language
- 24 public-domain starter hymns (numbered H1 to H24) and 10 ready-made service slides (welcome, visitors, announcements, birthdays, the Lord's Supper, giving, prayer, sermon, invitation, closing)
- Songs of the Church: import your own SOC PowerPoint or PDF files and call each hymn up by its SOC number, with a link to get SOC files online
- A welcome and switch guide on first start, for churches moving from EasyWorship
- A search box in the top bar that finds hymns by name, number or words, and Bible verses such as John 3:16
- Hymn pack sharing: right-click a song category to save it as one file another church can open from Import
- Slow PC mode for older computers (Settings, or the welcome guide)
- Auto-save every 2 minutes
- An update notice: when online, Ijosin reads one small file on justiceelliseyo.com (ijosin-latest.php) and offers the download page if a newer build exists. It sends nothing about the church. Raise IJOSIN_BUILD in tools/files/features.ts and the build number in that file for each release.
- Ctrl+A then Backspace closes the open song without removing its slides
- No error reporting to outside servers, no usage analytics, no online update checks, no online verse of the day or video list
- Its own data folder, so it never mixes with an installed FreeShow

## Building

The Windows installer is built by GitHub Actions (`.github/workflows/windows-build.yml`) on every push to `main` or by running the workflow by hand. The installer appears as a build artifact named `Ijosin-Deck-Windows`; a published release gets `Ijosin-Deck-Setup.exe` (and the same file as `Ijosin-Setup.exe` for old links).

`tools/rebrand.py` applies all Ijosin changes to a clean FreeShow checkout, so a newer FreeShow release can be rebranded the same way. `tools/hymns_to_show.py` and `tools/templates_to_show.py` turn the plain-text hymn and template lists into shows. `tools/to_fsb.py` converts verse-per-line Bible text into the Bible file format the app uses.
