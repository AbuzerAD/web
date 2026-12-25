/* Demo 1 — depth and motion.
   1. Puts the work reel on a perspective stage.
   2. Tilts each flagship screen and case-study cover toward the pointer, smoothed, and lets
      the loop sleep once it has settled.
   Does nothing under prefers-reduced-motion beyond the static stage. */
(function () {
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const finePointer = matchMedia("(hover: hover) and (pointer: fine)").matches;

  // 1. Reel stage
  document.querySelectorAll(".reel").forEach((reel) => {
    if (reel.parentElement.classList.contains("reel-stage")) return;
    const stage = document.createElement("div");
    stage.className = "reel-stage";
    reel.parentNode.insertBefore(stage, reel);
    stage.appendChild(reel);
  });

  if (reduce || !finePointer) return;

  // 2. Pointer tilt on the flagship screens
  const MAX_X = 4; // degrees, up and down
  const MAX_Y = 6; // degrees, left and right
  const EASE = 0.12; // share of the distance covered each frame

  document.querySelectorAll(".flag__media, .cs-cover").forEach((el) => {
    el.dataset.tilt = "";
    const soft = el.classList.contains("cs-cover") ? 0.5 : 1; // wide covers tilt half as far
    let tx = 0, ty = 0, x = 0, y = 0, raf = 0;

    const frame = () => {
      x += (tx - x) * EASE;
      y += (ty - y) * EASE;
      el.style.setProperty("--tilt-x", `${x.toFixed(3)}deg`);
      el.style.setProperty("--tilt-y", `${y.toFixed(3)}deg`);
      el.style.setProperty("--tilt-x-n", (x / MAX_X).toFixed(3));
      el.style.setProperty("--tilt-y-n", (y / MAX_Y).toFixed(3));
      if (Math.abs(tx - x) > 0.01 || Math.abs(ty - y) > 0.01) raf = requestAnimationFrame(frame);
      else raf = 0;
    };
    const wake = () => { if (!raf) raf = requestAnimationFrame(frame); };

    el.addEventListener("pointermove", (e) => {
      const r = el.getBoundingClientRect();
      const nx = ((e.clientX - r.left) / r.width) * 2 - 1;
      const ny = ((e.clientY - r.top) / r.height) * 2 - 1;
      ty = Math.max(-1, Math.min(1, nx)) * MAX_Y * soft;
      tx = Math.max(-1, Math.min(1, ny)) * -MAX_X * soft;
      wake();
    });
    el.addEventListener("pointerleave", () => { tx = 0; ty = 0; wake(); });
  });
})();
