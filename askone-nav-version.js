/* Public 모아답 version badge. Review versions must never replace the public badge. */
(function () {
  'use strict';
  var badges = document.querySelectorAll('#ufbar a.asknav b.version');
  if (!badges.length) return;

  fetch('/askone-version.json', { cache: 'no-store', credentials: 'same-origin' })
    .then(function (response) {
      if (!response.ok) throw new Error('모아답 version unavailable');
      return response.json();
    })
    .then(function (config) {
      var version = config && config.publicVersion;
      if (typeof version !== 'string' || !/^\d+\.\d+\.\d+$/.test(version)) return;
      var label = 'V' + version;
      badges.forEach(function (badge) {
        badge.textContent = label;
        var link = badge.closest('a.asknav');
        if (link) {
          var accessibleLabel = link.getAttribute('aria-label');
          if (accessibleLabel) {
            link.setAttribute('aria-label', accessibleLabel.replace(/^모아답 BETA(?=\s|$)/, '모아답 ' + label));
          }
        }
      });
    })
    .catch(function () {
      // Keep the neutral BETA badge and the original working navigation link.
    });
})();
