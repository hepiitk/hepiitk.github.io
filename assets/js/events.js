/* HEP@IITK — keeps the meeting box on the Home page up to date by itself.

   The build writes into the Home page every meeting that could still be shown
   in the box on the right, each with its dates (data-start, data-end). Every time
   someone opens the page, this script compares those dates with today's date in
   India and shows one box:

     the next meeting still to come     "Upcoming"  ->  "Happening now"
     else the one that has just ended   "Recently held", for RECENT_DAYS days
     else                               the general in-house symposium box

   So the box changes on its own, without a rebuild. Without JavaScript the page
   shows what was true on the day it was built.
   Keep RECENT_DAYS the same as RECENT_DAYS in _source/build_conferences.py. */
var RECENT_DAYS = 14;

(function () {
  "use strict";
  var boxes = Array.prototype.slice.call(document.querySelectorAll("[data-event-card]"));
  var fallback = document.querySelector("[data-event-fallback]");
  if (!boxes.length) return;

  var LABEL = { upcoming: "Upcoming", now: "Happening now", recent: "Recently held" };

  // today as "YYYY-MM-DD" in India, whatever the visitor's own time zone
  var today;
  try {
    today = new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Kolkata" }).format(new Date());
  } catch (err) {
    return;                         // a very old browser: keep what the build wrote
  }
  if (!/^\d{4}-\d{2}-\d{2}$/.test(today)) return;

  function plusDays(day, n) {
    var d = new Date(day + "T00:00:00Z");
    d.setUTCDate(d.getUTCDate() + n);
    return d.toISOString().slice(0, 10);
  }

  function status(box) {
    var start = box.getAttribute("data-start");
    var end = box.getAttribute("data-end") || start;
    if (start > today) return "upcoming";
    if (end >= today) return "now";
    if (plusDays(end, RECENT_DAYS) >= today) return "recent";
    return "past";
  }

  // the boxes are in date order: take the first one still to come,
  // otherwise the last one that has just ended
  var pick = null, lastRecent = null;
  boxes.forEach(function (box) {
    var st = status(box);
    if (!pick && (st === "upcoming" || st === "now")) pick = box;
    if (st === "recent") lastRecent = box;
  });
  pick = pick || lastRecent;

  boxes.forEach(function (box) { box.hidden = box !== pick; });
  if (fallback) fallback.hidden = !!pick;
  if (pick) {
    var label = pick.querySelector("[data-event-label]");
    if (label) label.textContent = LABEL[status(pick)] + " · " + label.getAttribute("data-kind");
  }
})();