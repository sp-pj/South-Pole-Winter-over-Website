# PJ at the South Pole: Hugo site

A lightweight photo journal built to post from a low-bandwidth connection.
The theme is custom and lives in `layouts/`, so there are no third-party themes to update or break.

## What's in here

| Path | What it is |
|---|---|
| `hugo.toml` | Site title, subtitle, arrival date for the day counter |
| `content/posts/` | One folder per post: `index.md` plus that post's photos |
| `content/about.md` | About page |
| `layouts/` | The theme (HTML templates) |
| `static/css/site.css` | All styling: colors, fonts, sizes |
| `tools/new_post.py` | Creates a post and shrinks its photos in one step |
| `netlify.toml` | Netlify build settings |
| `.github/workflows/hugo.yml` | GitHub Pages build (only if you host there instead) |

## One-time setup (do this before you deploy)

1. Install Hugo **extended** (macOS: `brew install hugo`), Git, and Pillow: `python3 -m pip install pillow pillow-heif`
2. Preview locally: `hugo server`, then open http://localhost:1313
3. Create a GitHub repo and push this folder to it:
   ```
   git init && git add . && git commit -m "Initial site"
   git branch -M main
   git remote add origin https://github.com/YOURNAME/pole-journal.git
   git push -u origin main
   ```
4. **Netlify:** Add new site → Import from Git → pick the repo. It reads `netlify.toml`, so just click Deploy.
   Then under Site configuration, change the site name (e.g. `pj-southpole.netlify.app`) or add a custom domain.
   Put that address in `baseURL` in `hugo.toml`.
5. Delete the sample posts in `content/posts/` and edit `hugo.toml` and `content/about.md`.
6. Test the full cycle (write → push → live) **before you deploy**.

## Posting from the Pole

```
python3 tools/new_post.py "First sunset" ~/Desktop/sunset-photos/
# edit content/posts/<date>-first-sunset/index.md (text + captions)
hugo server                      # optional: check it locally, offline
git add . && git commit -m "First sunset"
git push                         # do this during a satellite window
```

* Photos are resized to a 1600 px long edge at JPEG quality 80. That's typically 200–500 KB per real
  photo. For an even smaller upload, use `--max 1200 --quality 72`.
* Quick text-only update: `python3 tools/new_post.py "Quick note" --dispatch`
* Prep several posts offline and push them all at once. Git only sends the new files.
* If a push is interrupted, just run `git push` again.
* Name a photo `cover.jpg` to choose the header image. Otherwise the first photo becomes the cover.

### Writing posts

In `index.md`:

```
{{< gallery >}}                                   all photos in a tappable grid
{{< photo src="aurora.jpg" caption="..." >}}      one large photo with a caption
{{< fact label="Temperature" value="−98 °F" >}}   highlighted number box
```

Captions for gallery photos go in the front matter under `captions:`.
Set `dispatch: true` for a short update that shows as a text card on the home page.
Optional `dayNumber:` shows "Day 42" on the post.

## Features

* Large, high-contrast type for easy reading
* Home page with a live day counter and a countdown to sunset/sunrise
* Photo galleries with a full-screen viewer (tap, swipe, arrow keys)
* Images automatically resized and converted to WebP for readers
* Link previews with the cover photo when shared by text or email
* RSS feed at `/index.xml`, an archive grouped by month, and tags
