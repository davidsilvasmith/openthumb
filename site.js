"use strict";
{
  const $ = id => document.getElementById(id), root = document.documentElement;
  const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text) n.textContent = text; return n; };
  const calm = matchMedia("(prefers-reduced-motion:reduce)").matches;

  // On phones the analytics question waits until the first screen is out of the way. See .athero in site.css.
  const hero = document.querySelector(".hero");
  if (hero) {
    root.classList.add("athero");
    new IntersectionObserver(([e]) => root.classList.toggle("athero", e.intersectionRatio > .35), { threshold: .35 }).observe(hero);
  }

  // The recording on this page, if it has one. Each cue is [second it starts, line on the page] or [second, sound to caption].
  const audio = $("audio");
  if (audio) {
    const cues = JSON.parse(audio.dataset.cues);
    const play = $("play"), bar = $("bar"), toggle = $("toggle"), caption = $("caption"), label = play.querySelector(".lab");
    const lines = new Map([...document.querySelectorAll("[data-a]")].map(n => [n.dataset.a, n]));
    const words = n => [...n.childNodes].filter(c => c.nodeType === 3).map(c => c.data).join("").trim();
    let shown = -1, follow = true, timer = 0;

    const paint = () => {
      let now = -1; cues.forEach((c, i) => { if (audio.currentTime >= c[0] - .08) now = i; });
      if (now === shown) return;
      if (now < shown) lines.forEach(n => n.classList.remove("on"));
      for (let i = 0; i <= now; i++) lines.get(cues[i][1])?.classList.add("on");
      shown = now; if (now < 0) return;
      const line = lines.get(cues[now][1]);
      caption.textContent = line ? (line.classList.contains("p") ? "You: " : "") + words(line) : `[${cues[now][1]}]`;
      if (line && follow && !calm && !document.hidden) { line.closest(".m").scrollIntoView({ block: "center", behavior: "smooth" }); }
    };
    const failed = e => {
      if (e?.name === "AbortError") return; // paused before it got going
      stop(); bar.hidden = true; root.classList.remove("barred"); $("play-note").textContent = "The sound didn’t load. Every word is written out below."; };
    const stop = () => { clearInterval(timer); root.classList.remove("playing"); toggle.textContent = label.textContent = "Keep playing"; };
    const go = () => { if (audio.ended) { audio.currentTime = 0; shown = -1; lines.forEach(n => n.classList.remove("on")); } follow = true; audio.play().catch(failed); };

    audio.addEventListener("play", () => {
      root.classList.add("playing", "barred"); bar.hidden = false; toggle.textContent = "Pause"; label.textContent = "Pause";
      clearInterval(timer); timer = setInterval(paint, 80); paint();
    });
    audio.addEventListener("pause", () => { if (!audio.ended) stop(); });
    audio.addEventListener("ended", () => {
      stop(); toggle.textContent = label.textContent = "Play it again"; caption.replaceChildren("That’s it. ", Object.assign(el("a", "", "I want one"), { href: "#ask" }));
    });
    audio.addEventListener("error", failed);
    const flip = () => audio.paused ? go() : audio.pause();
    play.addEventListener("click", flip); toggle.addEventListener("click", flip);
    // If someone scrolls on their own, stop moving the page for them.
    ["wheel", "touchmove"].forEach(t => addEventListener(t, () => { follow = false; }, { passive: true }));
    addEventListener("keydown", e => { if (/^(Arrow|Page|Home|End|Tab)/.test(e.key)) follow = false; });
    if ("mediaSession" in navigator && "MediaMetadata" in window) {
      navigator.mediaSession.metadata = new MediaMetadata({ title: audio.dataset.title, artist: "OpenThumb", artwork: [{ src: "/img/icon2.png", sizes: "512x512", type: "image/png" }] });
      navigator.mediaSession.setActionHandler("play", go); navigator.mediaSession.setActionHandler("pause", () => audio.pause());
    }
  }

  // Little things to press on the feature pages.
  document.querySelectorAll(".pick button").forEach(b => b.addEventListener("click", () => { $(b.parentElement.dataset.reply).textContent = b.dataset.say; b.parentElement.remove(); }));
  document.querySelectorAll(".hand").forEach(b => b.addEventListener("click", () => {
    $("reply").textContent = b.dataset.say;
    if (b.dataset.takes !== "1") return;
    const item = b.closest("li"), row = el("li", "new", item.firstElementChild.textContent); $("its").append(row); item.remove();
  }));
  const ears = [...document.querySelectorAll(".ear")];
  ears.forEach(b => b.addEventListener("click", () => {
    b.setAttribute("aria-pressed", String(b.getAttribute("aria-pressed") !== "true"));
    const on = ears.filter(e => e.getAttribute("aria-pressed") === "true").length;
    $("ear-reply").textContent = on === 0 ? "Fine. I’ll just sit here." : on === ears.length ? "All ears." : "";
  }));
  const parts = [...document.querySelectorAll("[data-part]")];
  if (parts.length) {
    const light = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) document.querySelectorAll(".draw [data-p]").forEach(g => g.classList.toggle("lit", g.dataset.p.split(" ").includes(e.target.dataset.part))); }), { rootMargin: "-45% 0px -45% 0px" });
    parts.forEach(p => light.observe(p));
  }
  document.querySelectorAll(".menu").forEach(m => { addEventListener("click", e => { if (!m.contains(e.target)) m.open = false; }); addEventListener("keydown", e => { if (e.key === "Escape" && m.open) { m.open = false; m.firstElementChild.focus(); } }); });

  // Sign-ups go to Dave's Google Form. The email is sent first, so it's kept even if the question is skipped.
  const EMAIL = "entry.495024765", JOB = "entry.1096117255", FROM = "entry.2018671413";
  const post = (form, email, text) => fetch(form.action, { method: "POST", mode: "no-cors", body: new URLSearchParams({ [JOB]: text, [EMAIL]: email, [FROM]: "Sent from getopenthumb.com" }) });
  const forms = [...document.querySelectorAll("form.join")];

  const thanks = (box, big, small) => { box.replaceChildren(el("strong", "", big), el("p", "", small)); box.focus({ preventScroll: true }); };
  const joined = (form, email) => {
    const box = el("div", "done"); box.tabIndex = -1; box.setAttribute("role", "group"); box.setAttribute("aria-label", "You’re on the list");
    const ask = el("form", "tell"), name = el("label", "", "What should it do for you first?"), area = el("textarea"), send = el("button", "btn", "Tell Dave"), err = el("p", "err");
    area.id = "first"; name.htmlFor = "first"; area.maxLength = 1000; area.placeholder = "Tell me who I still owe a call."; send.type = "submit"; err.setAttribute("role", "alert"); err.hidden = true; ask.noValidate = true;
    ask.append(name, area, send, err, el("p", "note", "Skip it if you want. You’re already on the list."));
    ask.addEventListener("submit", async e => {
      e.preventDefault(); const text = area.value.trim();
      if (!text) { err.textContent = "Type something first. One sentence is plenty."; err.hidden = false; area.focus(); return; }
      err.hidden = true; send.disabled = true;
      try { await post(form, email, text); } catch { send.disabled = false; err.textContent = "That didn’t send. Your words are still here, so try again."; err.hidden = false; return; }
      thanks(box, "Got it.", "I read every one.");
    });
    box.append(el("strong", "", "You’re on the list."), ask); form.replaceWith(box); box.focus({ preventScroll: true });
    forms.filter(f => f !== form && f.isConnected).forEach(f => { const d = el("div", "done"); d.append(el("strong", "", "You’re on the list."), el("p", "", "I’ll email you when it’s ready.")); f.replaceWith(d); });
  };
  forms.forEach(form => {
    const mail = form.elements[EMAIL], err = form.querySelector(".err"), send = form.querySelector(".btn");
    form.noValidate = true;
    form.addEventListener("submit", async e => {
      e.preventDefault(); mail.value = mail.value.trim();
      if (!mail.value || !mail.checkValidity()) { err.textContent = mail.value ? "That email doesn’t look right." : "Type your email first."; err.hidden = false; mail.setAttribute("aria-invalid", "true"); mail.focus(); return; }
      err.hidden = true; mail.removeAttribute("aria-invalid"); send.disabled = true;
      try { await post(form, mail.value, form.elements[JOB].value); } catch { send.disabled = false; err.textContent = "That didn’t send. Try again."; err.hidden = false; return; }
      joined(form, mail.value);
    });
  });

  // The idea box on the sensors page sends the idea and the email together.
  document.querySelectorAll("form.idea").forEach(form => {
    const text = form.elements[JOB], mail = form.elements[EMAIL], err = form.querySelector(".err"), send = form.querySelector(".btn"); form.noValidate = true;
    const say = (msg, field) => { err.textContent = msg; err.hidden = false; field?.focus(); };
    form.addEventListener("submit", async e => {
      e.preventDefault(); mail.value = mail.value.trim();
      if (!text.value.trim()) return say("Type your idea first. One sentence is plenty.", text);
      if (!mail.value || !mail.checkValidity()) return say(mail.value ? "That email doesn’t look right." : "Add your email so I can write back.", mail);
      err.hidden = true; send.disabled = true;
      try { await post(form, mail.value, "Sensor idea: " + text.value.trim()); } catch { send.disabled = false; return say("That didn’t send. Your idea is still here, so try again."); }
      const box = el("div", "done"); box.tabIndex = -1; form.replaceWith(box); thanks(box, "Got it.", "That one goes on my list, and you’re on the list for a phone.");
    });
  });
}
