/* OpenThumb: page-view counting with Google Analytics 4. No pop-up. Off for anyone who opted out on /privacy/ or whose browser sends Global Privacy Control. */
(function (win, doc) {
  "use strict";
  var ID = "G-T85V8YZ1TN";
  var ORIGIN = "https://getopenthumb.com";
  var HOSTS = ["getopenthumb.com"];
  var KEY = "openthumb-analytics-choice-v1";
  var DISABLE = "ga-disable-" + ID;
  // European Economic Area, UK and Switzerland: counted without cookies.
  var NO_COOKIES = "AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE IS LI NO GB CH".split(" ");

  if (win.__openthumbAnalytics) return;
  win.__openthumbAnalytics = true;

  var live = win.location.protocol === "https:" && HOSTS.indexOf(win.location.hostname) !== -1;
  var hidden = !!doc.querySelector('meta[name="robots"][content*="noindex" i]');
  var gpc = !!(win.navigator && win.navigator.globalPrivacyControl === true);
  var choice = null;
  try { choice = win.localStorage.getItem(KEY); } catch (e) {}
  var active = false;

  function start() {
    if (active || !live || hidden || gpc || choice === "decline") return;
    active = true;
    win[DISABLE] = false;

    var path = String(win.location.pathname || "/").replace(/index\.html$/i, "");
    if (path.charAt(path.length - 1) !== "/" && !/\.[a-z0-9]+$/i.test(path)) path += "/";
    var page = ORIGIN + path; // No query string, no hash.
    var referrer = "";
    try {
      var r = new URL(doc.referrer);
      if (/^https?:$/.test(r.protocol)) referrer = r.origin;
    } catch (e) {}

    win.dataLayer = win.dataLayer || [];
    win.gtag = function () { win.dataLayer.push(arguments); };
    win.gtag("consent", "default", { ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied", analytics_storage: "granted" });
    win.gtag("consent", "default", { ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied", analytics_storage: "denied", region: NO_COOKIES });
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
    active = false;
    win[DISABLE] = true;
    doc.cookie.split(";").forEach(function (c) {
      var n = c.split("=")[0].trim();
      if (n === "_ga" || n.indexOf("_ga_") === 0) {
        doc.cookie = n + "=; Max-Age=0; Path=/; SameSite=Lax";
        doc.cookie = n + "=; Max-Age=0; Path=/; Domain=getopenthumb.com; SameSite=Lax";
      }
    });
  }

  if (gpc || choice === "decline") stop(); else start();

  // The switch on the privacy page.
  var off = doc.querySelector("[data-count]");
  if (!off) return;
  var said = doc.querySelector("[data-count-said]");
  function label() {
    off.hidden = gpc;
    off.textContent = choice === "decline" ? "Count me again" : "Don’t count me";
    said.textContent = gpc ? "Your browser asks sites not to track you, so you’re not counted." : choice === "decline" ? "You’re not counted in this browser." : "";
  }
  off.addEventListener("click", function () {
    choice = choice === "decline" ? "allow" : "decline";
    try { win.localStorage.setItem(KEY, choice); } catch (e) {}
    if (choice === "decline") stop(); else if (win.gtag) { active = true; win[DISABLE] = false; } else start();
    label();
  });
  label();
})(window, document);
