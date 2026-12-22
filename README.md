# OpenThumb

Tired of texting your agent? Put it in your pocket and just talk.

OpenThumb is a phone I'm building with an assistant that goes where you go. Don't like how something works? Say so, and it changes. It's a separate phone, so your computer stays just how you like it. **[Hear a day with it](https://getopenthumb.com/#day)**, or see [what works today](https://getopenthumb.com/diary/#works).

This repo is the website. Plain HTML, CSS and JavaScript, served by GitHub Pages from `main`. The phone work happens in [Omamobile](https://omamobile.org), led by Derek Ross.

## Changing the site

Every page is written by `build.py`. Change the words there, run `python3 build.py`, and commit what it writes. The diary, privacy and not-found pages keep their own words between `<main>` and `</main>`; the build only refreshes the header and footer around them.

- `site.css` and `site.js` are shared by every page. When you change either one, raise `V` in `build.py` so browsers pick it up.
- `audio/cues.json` says when each line in a recording starts. The page lights up that line as it plays.

## Credits

- **Pictures:** the phone in the pocket, the bedroom, the camera, the office, the party and the box were made with an AI image tool. That isn't the real phone. The photo of the phone on the test bench is real.
- **Voices:** made with [Pocket TTS](https://github.com/kyutai-labs/pocket-tts) by Kyutai, using its stock voices. The assistant and some of the restaurant chatter use voices from the [VCTK corpus](https://datashare.ed.ac.uk/handle/10283/3443) (CC BY 4.0). The person who answers is a donated voice (CC0). The recordings are previews, not the phone talking.
- **Room sounds:** generated from code. No samples.
- **Font:** Figtree, under the SIL Open Font License.
