const moveA = document.getElementById("move-a");
const moveB = document.getElementById("move-b");
let x = 0;
let y = 0;

function drawPlacement() {
  // The SVG grid starts at column 1 and uses 60 units per square.
  const a = 40 + 120 * x;
  const b = 40 + 120 * y;
  document.getElementById("part-a").setAttribute("transform", `translate(${a} 56)`);
  document.getElementById("part-b").setAttribute("transform", `translate(${b} 176)`);
  document.getElementById("terminals").setAttribute("d", `M${a} 56H280M${b} 176H280`);
  document.getElementById("pair").setAttribute("d", `M${a} 56V116H${b}V176`);

  const ap = 4 - 2 * x;
  const bq = 4 - 2 * y;
  const ab = 2 + 2 * Math.abs(x - y);
  document.getElementById("score").textContent =
    `配置 ${x}${y}：${ap} + ${bq} + 2×${ab} = ${ap + bq + 2 * ab} 点`;
  document.getElementById("board-title").textContent =
    `A は${x ? "右" : "左"}、B は${y ? "右" : "左"}。P と Q は右端に固定。`;
  moveA.textContent = x ? "A を左へ" : "A を右へ";
  moveB.textContent = y ? "B を左へ" : "B を右へ";
}

moveA.addEventListener("click", () => {
  x = 1 - x;
  drawPlacement();
});
moveB.addEventListener("click", () => {
  y = 1 - y;
  drawPlacement();
});
document.getElementById("moves").hidden = false;

const players = document.querySelectorAll("video");
for (const video of players) {
  video.muted = true;
  video.volume = 0;
  const sound = video.parentElement.querySelector(".sound");
  sound.hidden = false;
  sound.addEventListener("click", () => {
    const silent = video.muted || video.volume === 0;
    if (video.volume === 0) video.volume = 0.25;
    video.muted = !silent;
  });
  video.addEventListener("volumechange", () => {
    sound.textContent = video.muted || video.volume === 0 ? "音声をオン" : "音声をオフ";
  });
  video.addEventListener("play", () => {
    for (const other of players) {
      if (other !== video) other.pause();
    }
  });
}
