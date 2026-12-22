/* OpenThumb: opt-in page-view counting with Google Analytics 4. Nothing loads until a visitor says yes. */
(function (win, doc) {
  "use strict";
  var ID = "G-T85V8YZ1TN";
  var ORIGIN = "https://getopenthumb.com";
  var HOSTS = ["getopenthumb.com"];
  var KEY = "openthumb-analytics-choice-v1";
  var DISABLE = "ga-disable-" + ID;

  if (win.__openthumbAnalytics) return;
  win.__openthumbAnalytics = true;
  win[DISABLE] = true; // Off until the visitor opts in.

  // Only canonical, public, indexable HTTPS pages count.
  if (doc.querySelector('meta[name="robots"][content*="noindex" i]')) return;
  var live = win.location.protocol === "https:" && HOSTS.indexOf(win.location.hostname) !== -1;
  var gpc = !!(win.navigator && win.navigator.globalPrivacyControl === true);

  var choice = null;
  try { choice = win.localStorage.getItem(KEY); } catch (e) {}
  var active = false;

  var path = String(win.location.pathname || "/").replace(/index\.html$/i, "");
  if (path.charAt(0) !== "/") path = "/" + path;
  if (path.charAt(path.length - 1) !== "/" && !/\.[a-z0-9]+$/i.test(path)) path += "/";
  var page = ORIGIN + path; // No query string, no hash.

  var referrer = "";
  try {
    if (doc.referrer) {
      var r = new URL(doc.referrer);
      if (r.protocol === "https:" || r.protocol === "http:") referrer = r.origin;
    }
  } catch (e) {}

  var DENIED = { ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied", analytics_storage: "denied" };

  function clearCookies() {
    doc.cookie.split(";").forEach(function (c) {
      var n = c.split("=")[0].trim();
      if (n === "_ga" || n.indexOf("_ga_") === 0) {
        doc.cookie = n + "=; Max-Age=0; Path=/; SameSite=Lax";
        doc.cookie = n + "=; Max-Age=0; Path=/; Domain=getopenthumb.com; SameSite=Lax";
      }
    });
  }

  function start() {
    if (active || !live || gpc || choice !== "allow") return;
    active = true;
    win[DISABLE] = false;
    win.dataLayer = win.dataLayer || [];
    win.gtag = function () { win.dataLayer.push(arguments); };
    win.gtag("consent", "default", DENIED);
    win.gtag("consent", "update", { analytics_storage: "granted" });
    win.gtag("js", new Date());
    win.gtag("config", ID, {
      send_page_view: false,
      allow_google_signals: false,
      allow_ad_personalization_signals: false,
      page_location: page,
      page_referrer: referrer
    });
    win.gtag("event", "page_view", { send_to: ID, page_location: page, page_referrer: referrer, page_title: doc.title });
    var s = doc.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + ID;
    doc.head.appendChild(s);
  }

  function stop() {
    if (active && typeof win.gtag === "function") win.gtag("consent", "update", DENIED);
    active = false;
    win[DISABLE] = true;
    clearCookies();
  }

  function save(v) {
    choice = v;
    try { win.localStorage.setItem(KEY, v); } catch (e) {}
  }

  if (!live) return; // Previews, localhost and *.github.io never see the chooser or the tag.

  function el(tag, cls, text) {
    var n = doc.createElement(tag);
    if (cls) n.className = cls;
    if (text) n.textContent = text;
    return n;
  }

  var css = el("style");
  css.textContent =
    ".ot-ana{position:fixed;left:16px;bottom:16px;z-index:50;width:min(26rem,calc(100% - 32px));padding:1.1rem;background:#fff;color:#101214;border:3px solid #101214;border-radius:14px;box-shadow:0 10px 30px #1012142e;font:500 1rem/1.45 Figtree,system-ui,sans-serif}" +
    ".ot-ana[hidden]{display:none}.ot-ana p{margin:0 0 .8rem}.ot-ana .ot-row{display:flex;flex-wrap:wrap;gap:.6rem;align-items:center}" +
    ".ot-ana button{min-height:44px;padding:.4rem 1.1rem;border:2px solid #101214;border-radius:99px;background:#fff;color:#101214;font:700 1rem Figtree,system-ui,sans-serif;cursor:pointer}" +
    ".ot-ana button.ot-yes{background:#c1101c;border-color:#c1101c;color:#fff}.ot-ana button[disabled]{opacity:.55;cursor:default}" +
    ".ot-ana :focus-visible,.ot-choices:focus-visible{outline:3px solid #101214;outline-offset:3px}" +
    "footer .ot-choices{font:inherit;color:inherit;background:none;border:0;padding:0;text-decoration:underline;text-decoration-thickness:2px;text-underline-offset:.18em;cursor:pointer}footer .ot-choices:focus-visible{outline-color:#fff}";
  doc.head.appendChild(css);

  var panel = el("section", "ot-ana");
  panel.id = "ot-analytics";
  panel.setAttribute("aria-label", "Analytics choice");
  panel.hidden = true;
  panel.appendChild(el("p", "", "Can I count page views with Google Analytics? Only if you say yes. No ads, no tracking across other sites, and nothing from the answer box. Until you choose, nothing is sent to Google."));
  if (gpc) panel.appendChild(el("p", "", "Your browser’s Global Privacy Control is on, so analytics stays off."));
  var row = el("div", "ot-row");
  var yes = el("button", "ot-yes", "Allow analytics");
  var no = el("button", "", "No thanks");
  var link = el("a", "", "Privacy");
  yes.type = no.type = "button";
  link.href = "/privacy/";
  if (gpc) yes.disabled = true;
  row.appendChild(yes); row.appendChild(no); row.appendChild(link);
  panel.appendChild(row);
  doc.body.appendChild(panel);

  var foot = el("button", "ot-choices", "Analytics choices");
  foot.type = "button";
  foot.setAttribute("aria-controls", panel.id);
  foot.setAttribute("aria-expanded", "false");
  var nav = doc.querySelector('footer nav[aria-label="Footer"]') || doc.querySelector("footer");
  if (nav) nav.appendChild(foot);

  function show(open) {
    panel.hidden = !open;
    foot.setAttribute("aria-expanded", String(open));
  }

  yes.addEventListener("click", function () {
    if (gpc) return;
    save("allow");
    show(false);
    start();
    foot.focus();
  });
  no.addEventListener("click", function () {
    save("decline");
    show(false);
    stop();
    foot.focus();
  });
  foot.addEventListener("click", function () {
    show(panel.hidden);
    if (!panel.hidden) (gpc ? no : yes).focus();
  });
  doc.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && !panel.hidden) { show(false); foot.focus(); }
  });

  if (gpc) { stop(); show(false); return; }
  if (choice === "allow") { start(); } else { stop(); if (choice === null) show(true); }
})(window, document);
