const moveA = document.getElementById("move-a");
const moveB = document.getElementById("move-b");
const rule = document.getElementById("rule");
const english = document.documentElement.lang === "en";
let x = 0;
let y = 0;

function drawPlacement() {
  // The SVG grid starts at column 1 and uses 60 units per square.
  const a = 40 + 120 * x;
  const b = 40 + 120 * y;
  document.getElementById("part-a").setAttribute("transform", `translate(${a} 56)`);
  document.getElementById("part-b").setAttribute("transform", `translate(${b} 176)`);
  document.getElementById("terminals").setAttribute("d", `M${a} 56H280M${b} 176H280`);
  const pair = document.getElementById("pair");
  pair.setAttribute("d", `M${a} 56V116H${b}V176`);

  const ap = 4 - 2 * x;
  const bq = 4 - 2 * y;
  const ab = 2 + 2 * Math.abs(x - y);
  const wires = rule?.value === "one" ? 1 : 2;
  const penalty = x * (rule?.value === "five" ? 5 : rule?.value === "four" ? 4 : 0);
  pair.ownerSVGElement.classList.toggle("single", wires === 1);
  const total = ap + bq + wires * ab + penalty;
  const sum = `${ap} + ${bq} + ${wires}×${ab}${penalty ? ` + ${penalty}` : ""} = ${total}`;
  document.getElementById("score").textContent = english
    ? `Layout ${x}${y}: ${sum} points`
    : `配置 ${x}${y}：${sum} 点`;
  document.getElementById("board-title").textContent = english
    ? `A is on the ${x ? "right" : "left"}, B on the ${y ? "right" : "left"}. P and Q are fixed.`
    : `A は${x ? "右" : "左"}、B は${y ? "右" : "左"}。P と Q は右端に固定。`;
  moveA.textContent = english ? (x ? "Move A left" : "Move A right") : (x ? "A を左へ" : "A を右へ");
  moveB.textContent = english ? (y ? "Move B left" : "Move B right") : (y ? "B を左へ" : "B を右へ");
}

moveA.addEventListener("click", () => {
  x = 1 - x;
  drawPlacement();
});
moveB.addEventListener("click", () => {
  y = 1 - y;
  drawPlacement();
});
if (rule) {
  rule.addEventListener("change", drawPlacement);
  document.getElementById("reset").addEventListener("click", () => {
    x = y = 0;
    rule.value = "two";
    drawPlacement();
  });
}
drawPlacement();
document.getElementById("moves").hidden = false;

function preparePlayer(video) {
  video.muted = true;
  video.volume = 0;
  const sound = video.parentElement.querySelector(".sound");
  const on = english ? "Sound on" : "音声をオン";
  const off = english ? "Mute" : "音声をオフ";
  sound.hidden = false;
  sound.addEventListener("click", () => {
    const silent = video.muted || video.volume === 0;
    if (video.volume === 0) video.volume = 0.25;
    video.muted = !silent;
  });
  video.addEventListener("volumechange", () => {
    sound.textContent = video.muted || video.volume === 0 ? on : off;
  });
  video.addEventListener("play", () => {
    for (const other of document.querySelectorAll("video")) {
      if (other !== video) other.pause();
    }
  });
}

document.querySelectorAll("video").forEach(preparePlayer);

// A closed lesson has only download links. Attach media only after selection.
for (const film of document.querySelectorAll('details[name="film"]')) {
  film.addEventListener("toggle", () => {
    const current = film.querySelector(".player");
    if (!film.open) {
      if (current) {
        const video = current.querySelector("video");
        video.pause();
        video.removeAttribute("src");
        video.load();
        current.remove();
      }
      return;
    }
    if (current) return;
    const player = document.getElementById("film-player").content.firstElementChild.cloneNode(true);
    const video = player.querySelector("video");
    const title = film.querySelector("summary");
    preparePlayer(video);
    video.setAttribute("aria-label", title.textContent);
    video.addEventListener("error", () => {
      player.querySelector('[role="alert"]').hidden = false;
    });
    video.poster = film.dataset.poster;
    video.querySelector("track").src = film.querySelector('a[href$=".vtt"]').href;
    video.src = film.querySelector('a[href$=".mp4"]').href;
    title.after(player);
    // Closing a tall lesson above this one can move the new player off screen.
    title.scrollIntoView({ block: "start" });
  });
}
