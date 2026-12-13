# Interactive Christmas Tree 🎄
**▶ Try it live: https://nobodyhh401.github.io/christmas-tree/**

A glowing 3D particle Christmas tree that runs in the browser — your photos hang on it as framed ornaments.

Open a wrapped gift to start: the tree builds itself, the star lights up, music begins and your greeting forms out of sparkles.

## Try it

Open `index.html` in a browser (Chrome or Safari). No install needed.

- **Add photos** — click "＋ Add photos" or drag photos onto the page (they're saved in your browser only)
- **Drag** to spin the tree, **click a photo** to fly to it, **click the star** to show all photos
- Tap **?** for all controls

## Make it yours

**Greeting:** open `index.html`, search for `const TITLE`, and change the two lines:

```js
const TITLE = 'Merry Christmas';
const LINE3 = '— with love ♥';
```

**Music:** the song isn't included. Download any song (for example
["We Wish You A Merry Christmas (Lounge Vocal)" by Art_Roseman on Pixabay](https://pixabay.com/music/search/we%20wish%20you%20a%20merry%20christmas%20lounge/)),
name it `song.mp3`, and put it next to `index.html`.

## Share it as one page with your photos built in (macOS)

```sh
python3 build-site.py ~/path/to/photos-folder [~/path/to/song.mp3]
```

This makes a `site/` folder (`index.html` + `song.m4a`) you can upload to any static host. Photos are resized and all their metadata (including GPS location) is removed. It uses the macOS tools `sips` and `afconvert`.

> ⚠️ Don't commit `site/` — it contains your photos. It's already in `.gitignore`.

## Credits

- Ornament frame: J.-L. David's "Mars Disarmed by Venus" frame, photo by Sailko — [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)
