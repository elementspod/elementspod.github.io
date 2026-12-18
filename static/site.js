// Click-to-play videos: show the YouTube thumbnail, load the player only when clicked.
document.addEventListener("click", function (ev) {
  var btn = ev.target.closest(".yt-facade");
  if (!btn) return;
  ev.preventDefault();
  var id = btn.getAttribute("data-yt");
  var frame = document.createElement("iframe");
  frame.src = "https://www.youtube-nocookie.com/embed/" + id + "?autoplay=1";
  frame.title = btn.getAttribute("aria-label") || "Episode video";
  frame.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture";
  frame.allowFullscreen = true;
  btn.replaceWith(frame);
});

// "Send to my phone": the phone's own share sheet where there is one,
// otherwise a QR code to scan plus a copy-link button.
(function () {
  var open = document.querySelector("[data-share]");
  var panel = document.getElementById("share-panel");
  if (!open || !panel) return;
  var url = location.href.split("#")[0];
  var title = document.title;
  var isTouch = window.matchMedia("(pointer: coarse)").matches;

  if (isTouch && navigator.share) {
    open.textContent = "Share";
    open.addEventListener("click", function () {
      navigator.share({ title: title, url: url }).catch(function () {});
    });
    return;
  }

  open.addEventListener("click", function () {
    if (!panel.hidden) { panel.hidden = true; return; }
    var box = panel.querySelector(".qr");
    if (!box.firstChild && window.qrcode) {
      var qr = qrcode(0, "M");
      qr.addData(url);
      qr.make();
      box.innerHTML = qr.createSvgTag({ cellSize: 4, margin: 2, scalable: true, alt: "QR code for this page" });
    }
    panel.querySelector(".share-url").textContent = url;
    panel.hidden = false;
  });
  panel.querySelector("[data-close]").addEventListener("click", function () { panel.hidden = true; });
  panel.querySelector("[data-copy]").addEventListener("click", function (ev) {
    var b = ev.currentTarget;
    (navigator.clipboard ? navigator.clipboard.writeText(url) : Promise.reject()).then(
      function () { b.textContent = "Copied"; setTimeout(function () { b.textContent = "Copy link"; }, 1800); },
      function () { b.textContent = "Select the link above"; }
    );
  });
})();

// "More players": copy the RSS link; close the list when clicking elsewhere.
document.addEventListener("click", function (ev) {
  var b = ev.target.closest("[data-copy-rss]");
  if (b) {
    var url = b.getAttribute("data-copy-rss");
    (navigator.clipboard ? navigator.clipboard.writeText(url) : Promise.reject()).then(
      function () { b.textContent = "Copied"; setTimeout(function () { b.textContent = "Copy RSS link"; }, 1800); },
      function () { b.textContent = "Select the link above"; }
    );
    return;
  }
  document.querySelectorAll("details.more[open]").forEach(function (d) {
    if (!d.contains(ev.target)) d.removeAttribute("open");
  });
});
