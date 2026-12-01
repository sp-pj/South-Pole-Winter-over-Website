---
title: "{{ replace (substr .File.ContentBaseName 11) "-" " " | title }}"
date: {{ .Date }}
dayNumber:
coverCaption: ""
# cover: "sunset.jpg"     # which photo is the cover (default: the one named cover.jpg)
# coverFocus: "top"       # which part to keep when cropped: top, bottom, left, right, "top left", or "50% 30%"
tags: []
# dispatch: true      # uncomment for a short text-only "quick update"
captions:
  # photo-name.jpg: "Caption text"
---

Write your update here. Put photos in this same folder; name one `cover.jpg` to make it the header image.

{{ "{{< gallery >}}" }}
