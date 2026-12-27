# Hymnthem

Free, offline worship presentation for churches: hymns and song lyrics, Bible verses, pictures and video on a second screen, with a stage view and a phone remote over local Wi-Fi.

Created by Justice Ellis Eyo.

## What's different from FreeShow

Hymnthem is based on [FreeShow](https://github.com/ChurchApps/FreeShow) by ChurchApps (version 1.6.8), free software under the GNU GPL v3. Hymnthem is released under the same licence (see LICENSE). Changes:

- Hymnthem name, logo and charcoal colour scheme
- Nine Bibles that work offline, shipped with the app: KJV, ASV, WEB, Berean Standard Bible, Revised Version 1885, Darby (public domain), and the Biblica® Open Yoruba, Igbo and Hausa Contemporary Bibles (CC BY-SA 4.0, from eBible.org). See `bibles/BIBLE-LICENCES.txt`.
- No error reporting to outside servers, no online update checks, no online video list
- Its own data folder, so it never mixes with an installed FreeShow

## Building

The Windows installer is built by GitHub Actions (`.github/workflows/windows-build.yml`) on every push to `main` or by running the workflow by hand. The installer appears as a build artifact named `Hymnthem-Windows`.

`tools/rebrand.py` applies all Hymnthem changes to a clean FreeShow checkout, so a newer FreeShow release can be rebranded the same way. `tools/to_fsb.py` converts verse-per-line Bible text into the Bible file format the app uses.
