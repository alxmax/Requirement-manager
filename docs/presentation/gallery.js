function addVideos(section) {
  const grid = section.querySelector(".walkthroughs");
  const library = [];
  const upcoming = document.createElement("div");
  upcoming.className = "upcoming";
  upcoming.innerHTML = "<h3>Upcoming videos</h3><ul></ul>";
  const list = upcoming.querySelector("ul");
  for (const [index, entry] of walkthroughVideos.entries()) {
    if (!entry.src) {
      const row = document.createElement("li");
      row.innerHTML =
        '<span class="subject"></span><span class="filmTitle"></span><span class="soon"><svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 2"/></svg>Coming soon</span>';
      row.querySelector(".subject").textContent = entry.topic || "Walkthrough";
      row.querySelector(".filmTitle").textContent = entry.title;
      list.append(row);
      continue;
    }
    const article = document.createElement("article");
    const palette = index % 3;
    article.className = "tutorial palette" + palette;
    article.innerHTML = `<div class="screening">
      <video controls playsinline preload="none" hidden></video>
      <button class="still">
        <span class="stillArt" aria-hidden="true">${palette === 0 ? icon("git", 124) : palette === 1 ? icon("map", 120) : icon("cli", 120)}</span>
        <span class="playMark">${icon("play", 23)}</span><span class="topic"></span>
      </button>
      <div class="mediaMessage" role="status" hidden><span>Video unavailable in this player.</span><button>Try again</button></div>
     </div><h3></h3><p></p><div class="downloads"></div>`;
    const find = (q) => article.querySelector(q),
      movie = find("video"),
      still = find(".still"),
      message = find(".mediaMessage");
    movie.src = entry.src;
    movie.setAttribute("aria-label", entry.title);
    still.setAttribute("aria-label", "Play " + entry.title);
    if (entry.poster) {
      const img = document.createElement("img");
      img.src = entry.poster;
      img.alt = "";
      img.loading = "lazy";
      still.prepend(img);
      img.onload = () => {
        find(".stillArt").hidden = true;
        still.classList.add("hasPoster");
      };
    }
    find(".topic").textContent = entry.topic || "Walkthrough";
    if (entry.duration) {
      const length = document.createElement("span");
      length.className = "videoDuration";
      length.textContent = entry.duration;
      still.append(length);
    }
    find("h3").textContent = entry.title;
    find("p").textContent = entry.description;
    function attach(label, url) {
      const a = document.createElement("a");
      a.textContent = label;
      a.href = url;
      a.rel = "noopener";
      a.target = "_blank";
      find(".downloads").append(a);
    }
    attach("Original MP4", entry.src);
    for (const [name, url] of entry.slides || []) attach(name + " (PDF)", url);
    function unavailable() {
      movie.hidden = true;
      message.hidden = false;
    }
    function play() {
      if (movie.error) movie.load();
      still.hidden = message.hidden = true;
      movie.hidden = false;
      movie.play().catch((err) => {
        if (err.name === "NotSupportedError") unavailable();
      });
      movie.focus({ preventScroll: true });
    }
    still.onclick = play;
    find(".mediaMessage button").onclick = play;
    movie.addEventListener("error", unavailable);
    movie.addEventListener("play", () => {
      for (const other of library) if (other !== movie && !other.paused) other.pause();
    });
    library.push(movie);
    grid.append(article);
  }
  if (list.childElementCount) section.append(upcoming);
}
