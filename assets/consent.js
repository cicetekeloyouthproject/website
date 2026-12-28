// Google Ads click counting. Until the visitor answers, Google is contacted without cookies and without the ad click ID.
// After "Accept" it uses cookies. After "No, thank you" the site sends Google nothing more.
// The IDs come from content/ads.json; when they are empty, this file is not on the page.
(function () {
  var box = document.getElementById('consent');
  if (!box) return;
  var KEY = 'cyp-ads-consent';
  var id = box.dataset.adsId;
  var opener = null;

  function saved() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function save(v) { try { localStorage.setItem(KEY, v); } catch (e) { /* private mode: ask again next time */ } }

  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }

  var loaded = false;    // the Google tag is on this page
  var cookies = false;   // the visitor accepted
  var counting = false;  // clicks on this page go to Google
  function load(accepted) {
    counting = true;
    if (accepted) cookies = true;
    var state = accepted ? 'granted' : 'denied';
    if (loaded) {
      if (accepted) gtag('consent', 'update', { ad_storage: state, ad_user_data: state });
      return;
    }
    loaded = true;
    // Personalised ads stay off, also after "Accept".
    gtag('consent', 'default', {
      ad_storage: state, ad_user_data: state,
      ad_personalization: 'denied', analytics_storage: 'denied'
    });
    gtag('set', 'ads_data_redaction', true); // without cookies, leave out the ad click ID
    gtag('js', new Date());
    gtag('config', id);
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(id);
    document.head.appendChild(s);
  }

  function clearCookies() {
    document.cookie.split(';').forEach(function (c) {
      var name = c.split('=')[0].trim();
      if (name.indexOf('_gcl') !== 0) return;
      var end = '=; Max-Age=0; path=/';
      document.cookie = name + end;
      document.cookie = name + end + '; domain=' + location.hostname;
      document.cookie = name + end + '; domain=.' + location.hostname;
    });
  }

  function show() { box.hidden = false; }
  function hide() { box.hidden = true; if (opener) { opener.focus(); opener = null; } }

  box.querySelector('[data-consent="yes"]').addEventListener('click', function () {
    save('yes'); load(true); hide();
  });
  box.querySelector('[data-consent="no"]').addEventListener('click', function () {
    save('no'); counting = false; clearCookies(); hide();
    if (cookies) location.reload(); // removes the Google tag, which could write its cookies again
  });
  document.querySelectorAll('[data-consent-open]').forEach(function (b) {
    b.addEventListener('click', function () {
      opener = b; show(); box.querySelector('button').focus();
    });
  });

  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a || !counting) return;
    var give = a.href === box.dataset.donateUrl;
    var mail = a.getAttribute('href') === 'mailto:' + box.dataset.email;
    if (!give && !mail) return;
    var data = { send_to: id + '/' + (give ? box.dataset.labelDonate : box.dataset.labelEmail) };
    if (give && !(e.ctrlKey || e.metaKey || e.shiftKey || e.altKey)) {
      // Wait for Google to receive the click, at most 0.8 seconds, then open Dai cistai.
      e.preventDefault();
      var gone = false;
      var go = function () { if (!gone) { gone = true; location.href = a.href; } };
      data.event_callback = go;
      setTimeout(go, 800);
    }
    gtag('event', 'conversion', data);
  });

  var answer = saved();
  if (answer === 'yes') load(true);
  else if (answer !== 'no') { load(false); show(); }
})();
