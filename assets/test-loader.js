/* test.html?m=chap&id=c0034   -> one chapter part
   Loads data/chap/<code>.js, builds the questions, then starts the engine. */
(function () {
  var H = window.HubCommon, C = window.HUB_CONFIG;
  var P = new URLSearchParams(location.search);
  var id = P.get("id"), subject = "CH";
  function $(i) { return document.getElementById(i); }
  function fail(msg, sub) {
    $("loadingScreen").classList.add("err");
    $("loadMsg").textContent = msg; $("loadSub").textContent = sub || ""; $("loadBack").style.display = "inline-block";
  }
  if (!id || id.charAt(0) !== "c") { fail("This test link is incomplete.", "Open the Hub, choose a test and press Start."); return; }
  $("loadSub").textContent = "Chapter test";

  H.loadData(id).then(function (t) {
    var b = H.buildTest(t, subject, C.year);
    if (!b.questions.length) { fail("This test has no questions.", id); return; }
    window.MOCK_CFG = b.cfg; window.MOCK_QUESTIONS = b.questions;
    var sc = document.createElement("script");
    sc.src = "assets/engine.js";
    sc.onload = function () { $("loadingScreen").style.display = "none"; };
    sc.onerror = function () { fail("The test engine could not be loaded.", "assets/engine.js is missing or unreachable."); };
    document.body.appendChild(sc);
  }).catch(function (e) { var d = H.describeError(e); fail(d.msg, d.sub); });
})();
