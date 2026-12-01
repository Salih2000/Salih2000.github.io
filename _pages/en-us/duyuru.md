---
page_id: away
layout: page
title: Notice
permalink: /duyuru/
# The away notice as an address of its own, for sharing as a link: the card that chat apps build from it shows the
# crawling soldier (a looping GIF; an app that does not animate link cards shows its first frame) with the notice
# text. A person who opens the link is sent on to the home page by the script below, where the notice pops up;
# programs that build link cards do not run scripts, so they read this page. It is linked from nowhere on the site.
# The text is the same as away_notice.text in about.md. Remove this page and assets/away/ together with the notice.
description: "To my friends, family, colleagues, partners and allies: I'll be away from 5 to 31 December (05.12.2026 – 31.12.2026), doing my military service. I won't have internet access during that time, and only limited access to my phone. I'll be back in the first week of January. See you soon!"
og_image: https://salihkilic.net/assets/away/away-card-en.gif
noindex: true
sitemap: false
---

<script>
  window.location.replace("{{ site.baseurl }}/{% unless site.active_lang == site.default_lang %}{{ site.active_lang }}/{% endunless %}");
</script>

<img src="{{ '/assets/away/away-card-en.gif' | relative_url }}" alt="A drawing of a soldier crawling on the ground" width="600" height="377" class="img-fluid rounded z-depth-1">
