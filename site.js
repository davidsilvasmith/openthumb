"use strict";
{
  const $ = id => document.getElementById(id);

  // Permission text follows what Omamobile's compiler reports for each file.
  const asks = {
    promises: { why: "It reads this file:", list: "~/promises.json", done: "Your promises are on the home screen." },
    projects: { why: "It reads this file:", list: "~/projects.json", done: "Your projects are on the home screen." },
    person: { why: "It reads this file:", list: "~/people.json", done: "The next person to call is on the home screen." }
  };
  const slot = $("slot"), sheet = $("sheet"), undo = $("undo"), buttons = [...document.querySelectorAll("button.ask")];
  const sources = { promises: $("file-code").textContent };
  const still = matchMedia("(prefers-reduced-motion:reduce)").matches;
  let pending = null, last = null;

  const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text) n.textContent = text; return n; };
  const say = text => { $("say").textContent = text; };
  const press = name => buttons.forEach(b => b.setAttribute("aria-pressed", String(b.dataset.ask === name)));

  const tiles = {
    promises() {
      const t = el("div", "tile land"); t.append(el("small", "", "I promised"));
      for (const [what, day] of [["Estimate, Alex", "Tue"], ["Call back, Mom", "Wed"], ["Photos, Priya", "Fri"]]) {
        const r = el("span", "row", what); r.append(el("b", "", day)); t.append(r);
      }
      return t;
    },
    projects() {
      const t = el("div", "tile land"); t.append(el("small", "", "Projects"));
      for (const [name, next] of [["Kitchen", "Pick the tile"], ["Spring meetup", "Book the room"], ["Taxes", "Find the 1099s"]]) {
        const r = el("span", "item", name); r.append(el("b", "", `Next: ${next}`)); t.append(r);
      }
      return t;
    },
    person() {
      const t = el("div", "tile land");
      t.append(el("small", "", "Call next"), el("span", "who", "Alex"), el("span", "", "Fixing the deck"), el("span", "item", "Last talked: Tuesday"), el("b", "", "You owe: a yes or no on the estimate"));
      return t;
    }
  };

  const empty = () => { const h = el("div", "hint"); h.append("Go on.", el("br"), "Ask it something."); slot.replaceChildren(h); undo.hidden = true; press(null); };

  const colour = (node, text) => {
    // Strings, numbers and declaration words, added as text nodes.
    const re = /("(?:[^"\\]|\\.)*")|\b(widget|source|state|let|for|in|at|meta|onTap|every|persist|json)\b|\b(\d+(?:x\d+|s)?)\b/g;
    let i = 0, m; node.replaceChildren();
    while ((m = re.exec(text))) { node.append(text.slice(i, m.index), el("span", m[1] ? "s" : m[2] ? "k" : "n", m[0])); i = re.lastIndex; }
    node.append(text.slice(i));
  };
  const showFile = async name => {
    if (!sources[name]) { try { const r = await fetch(`/widgets/${name}.owl`); if (!r.ok) return; sources[name] = (await r.text()).trimEnd(); } catch { return; } }
    if (last !== name && pending !== name) return;
    colour($("file-code"), sources[name]); $("file-name").textContent = `${name}.owl`; $("file-link").href = `/widgets/${name}.owl`;
  };

  const ask = name => {
    const a = asks[name]; pending = name; press(name);
    $("sheet-title").textContent = `Allow “${name}”?`; $("sheet-why").textContent = a.why;
    $("sheet-list").textContent = a.list; $("sheet-list").hidden = !a.list; sheet.hidden = false; showFile(name);
    say(`The phone is asking whether to allow ${name}.`);
    $("allow").focus({ preventScroll: true });
    const box = $("device").getBoundingClientRect();
    if (box.bottom > innerHeight + 60) $("device").scrollIntoView({ block: "end", behavior: still ? "auto" : "smooth" });
  };
  const close = () => { sheet.hidden = true; const b = buttons.find(b => b.dataset.ask === pending); pending = null; return b; };

  buttons.forEach(b => b.addEventListener("click", () => ask(b.dataset.ask)));
  $("allow").addEventListener("click", () => {
    const name = pending; close(); last = name;
    const land = () => {
      if (last !== name || pending) return;
      const t = tiles[name](); slot.replaceChildren(t); undo.hidden = false; say(asks[name].done);
      undo.focus({ preventScroll: true });
    };
    if (still) return land();
    const glove = $("press"); glove.classList.remove("go"); void glove.offsetWidth; glove.classList.add("go"); setTimeout(land, 470);
  });
  $("deny").addEventListener("click", () => { const b = close(); if (last) press(last); else empty(); say("Not allowed. Nothing changed."); b?.focus({ preventScroll: true }); });
  undo.addEventListener("click", () => { const b = buttons.find(b => b.dataset.ask === last); last = null; empty(); say("Undone. The file is gone."); b?.focus({ preventScroll: true }); });

  colour($("file-code"), sources.promises);
  empty();

  // The answer goes to Dave's Google Form. The form insists on an email, so a skipped one is marked as such.
  const EMAIL = "entry.495024765", JOB = "entry.1096117255", FROM = "entry.2018671413";
  document.querySelectorAll("form.job").forEach(form => {
    const job = form.elements[JOB], mail = form.elements[EMAIL], err = form.querySelector(".err"), send = form.querySelector(".btn");
    mail.required = false;
    const wake = () => form.classList.toggle("on", form.classList.contains("on") || !!job.value.trim());
    job.addEventListener("input", wake); wake();
    form.querySelectorAll(".chips button").forEach(b => b.addEventListener("click", () => { job.value = b.textContent; wake(); job.focus(); }));
    form.addEventListener("submit", async e => {
      e.preventDefault();
      const text = job.value.trim(), email = mail.value.trim();
      if (!text) { err.textContent = "Type something first. One sentence is plenty."; err.hidden = false; job.focus(); return; }
      err.hidden = true; send.disabled = true;
      try {
        await fetch(form.action, { method: "POST", mode: "no-cors", body: new URLSearchParams({ [JOB]: text, [EMAIL]: email || "no-email@getopenthumb.com", [FROM]: "Sent from getopenthumb.com" }) });
      } catch {
        send.disabled = false; err.textContent = "That didn’t send. Your words are still here, so try again."; err.hidden = false; return;
      }
      const done = el("div", "done"), pic = el("img"), words = el("div"), p = el("p", "", email ? "I read every one. I’ll write back if I try it. " : "I read every one. If I try it, it’ll be in the build diary. "), a = el("a", "", "Post it in public too");
      pic.src = "/img/thumb-up.webp"; pic.alt = ""; pic.width = 446; pic.height = 560;
      a.href = `https://github.com/davidsilvasmith/openthumb/issues/new?template=job.yml&title=${encodeURIComponent(text.slice(0, 80))}&want=${encodeURIComponent(text)}`;
      p.append(a, " if you want other people to add to it."); words.append(el("strong", "", "Got it."), p);
      done.append(pic, words); done.tabIndex = -1; done.setAttribute("role", "status"); form.replaceWith(done); done.focus({ preventScroll: true });
    });
  });
}
