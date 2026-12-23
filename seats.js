/* Seats per batch. Number = people who have signed up (0 to 4). Leave a batch out if the number is not known. */
(function () {
  var SIGNED = {
    'Bikaner + Khichan 2027-01-26': 3
  };
  if (window.__seatsPreview) SIGNED = window.__seatsPreview;
  var MAX = 4, RUN = 3;
  document.querySelectorAll('.uprow').forEach(function (r) {
    var b = r.querySelector('.upt b'), a = r.querySelector('a.btn'); if (!b) return;
    var n = SIGNED[b.textContent.trim() + ' ' + r.getAttribute('data-end')], known = typeof n === 'number', t, c = '';
    if (!known) t = 'Max ' + MAX + ' seats · needs ' + RUN + ' to confirm';
    else {
      n = Math.max(0, Math.min(MAX, n)); var left = MAX - n, need = RUN - n;
      if (!left) { t = 'Full'; c = 'full'; if (a) { a.textContent = 'Waitlist'; a.href = a.href.replace('I%20would%20like%20to%20book', 'please%20add%20me%20to%20the%20waitlist%20for'); } }
      else if (need <= 0) { t = 'Confirmed · ' + left + (left === 1 ? ' seat left' : ' seats left'); c = 'go'; }
      else t = left + ' of ' + MAX + ' seats left' + (n ? ' · ' + need + ' more to confirm' : ' · needs ' + RUN + ' to confirm');
    }
    var s = document.createElement('span'); s.className = 'ups ' + c;
    if (known) { var d = document.createElement('span'); d.className = 'dots'; d.setAttribute('aria-hidden', 'true'); for (var i = 0; i < MAX; i++) { var x = document.createElement('i'); if (i < n) x.className = 'on'; d.appendChild(x); } s.appendChild(d); }
    s.appendChild(document.createTextNode(t)); r.appendChild(s);
  });
})();
