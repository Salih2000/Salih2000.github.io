---
page_id: away
layout: page
title: Duyuru
# the link card in WhatsApp and the browser tab show only the name, without "Duyuru" (Salih, 3 December 2026)
name_only_title: true
permalink: /duyuru/
# The away notice as an address of its own, for sharing as a link: the card that chat apps build from it shows the
# crawling soldier (a looping GIF; an app that does not animate link cards shows its first frame) with the notice
# text. A person who opens the link is sent on to the home page by the script below, where the notice pops up;
# programs that build link cards do not run scripts, so they read this page. It is linked from nowhere on the site.
# The text is the same as away_notice.text in about.md. Remove this page and assets/away/ together with the notice.
description: "Dostlarıma, aile eşrafıma, iş arkadaşlarıma, ortaklarıma ve müttefiklerime: 5–31 Aralık (05.12.2026 – 31.12.2026) arasında askerlik hizmetimi yapacağım. Bu süreçte internet erişimim olmayacak, telefona da ancak sınırlı erişebileceğim. Ocak ayının ilk haftası itibarıyla döneceğim. Görüşmek üzere!"
og_image: https://salihkilic.net/assets/away/away-card-tr.gif
noindex: true
sitemap: false
---

<script>
  window.location.replace("{{ site.baseurl }}/{% unless site.active_lang == site.default_lang %}{{ site.active_lang }}/{% endunless %}");
</script>

<img src="{{ '/assets/away/away-card-tr.gif' | relative_url }}" alt="Yerde sürünen bir asker çizimi" width="600" height="377" class="img-fluid rounded z-depth-1">
