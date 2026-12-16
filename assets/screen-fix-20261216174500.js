/* Keep the tab bar on the bottom of the screen (Josh, 16 Dec 2026).
   In the iPhone home screen app, Safari sometimes keeps a shortened screen height after the keyboard
   closes or after coming back from another app (about a keyboard's worth, ~290pt). Everything with
   position:fixed; bottom:0, like the tab bar, then sits partway up the screen over the page.
   This notices the short height and makes Safari measure the screen again (hide #root for one
   reflow, then show it and put the scroll back). Home screen app on iPhone/iPad only; it does
   nothing in a normal browser tab, where the address bar changes the height on purpose.
   Source copy: src/lib/screenFix.ts (or public/), loaded from index.html. */
;(function () {
  if (window.__rtbScreenFix) return
  window.__rtbScreenFix = true
  var ua = navigator.userAgent || ''
  var iphone = /iPhone|iPod/.test(ua)
  var ios = iphone || /iPad/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1)
  var standalone = navigator.standalone === true || (window.matchMedia && matchMedia('(display-mode: standalone)').matches)
  if (!ios || !standalone) return

  var vv = window.visualViewport
  var tall = {} // tallest clean height seen, per orientation
  var tries = 0
  var timers = []
  var accepted = '' // a short height that one fix attempt could not change: leave it alone until it changes

  function side() { return window.innerWidth > window.innerHeight ? 'l' : 'p' }
  function typing() {
    var a = document.activeElement
    if (!a || a === document.body) return false
    var t = a.tagName
    if (t === 'TEXTAREA' || t === 'SELECT' || a.isContentEditable) return true
    if (t !== 'INPUT') return false
    return !/^(button|submit|reset|checkbox|radio|range|color|file|image)$/i.test(a.type || '')
  }
  function note() {
    if (typing()) return
    var k = side(), h = window.innerHeight
    if (!tall[k] || h > tall[k]) tall[k] = h
  }
  function gap() {
    var k = side(), h = window.innerHeight, want = tall[k] || 0
    // iPhone portrait: the app fills the screen below the status bar (62pt at most)
    if (iphone && k === 'p') want = Math.max(want, Math.max(screen.width, screen.height) - 80)
    var g = want - h
    if (vv && Math.abs(vv.scale - 1) < 0.01) g = Math.max(g, h - vv.height - vv.offsetTop, vv.offsetTop)
    return g
  }
  function shape() { return side() + window.innerHeight + ':' + (vv ? Math.round(vv.height) + ':' + Math.round(vv.offsetTop) : '') }
  function stuck() {
    return document.visibilityState === 'visible' && !typing() && gap() > 24 && shape() !== accepted
  }
  function heal() {
    if (!stuck()) { tries = 0; return }
    if (tries >= 2) return // could not fix it this time; wait for the next keyboard or app switch
    tries++
    var root = document.getElementById('root')
    if (!root) return
    var se = document.scrollingElement || document.documentElement
    var x = se.scrollLeft, y = se.scrollTop
    var kept = []
    var all = root.querySelectorAll('*')
    for (var i = 0; i < all.length; i++) {
      var el = all[i]
      if (el.scrollTop || el.scrollLeft) kept.push([el, el.scrollLeft, el.scrollTop])
    }
    root.style.display = 'none'
    void root.offsetHeight
    root.style.display = ''
    void root.offsetHeight
    for (var j = 0; j < kept.length; j++) { kept[j][0].scrollLeft = kept[j][1]; kept[j][0].scrollTop = kept[j][2] }
    window.scrollTo(x, y)
    var before = shape()
    setTimeout(function () { if (stuck() && shape() === before) accepted = before; else note() }, 150)
  }
  function soon(ms) {
    var list = ms || [150, 600]
    for (var i = 0; i < list.length; i++) timers.push(setTimeout(heal, list[i]))
  }
  function fresh() { tries = 0; soon() }

  note()
  window.addEventListener('resize', function () { note(); soon([200]) })
  if (vv) vv.addEventListener('resize', function () { soon([200]) })
  window.addEventListener('orientationchange', function () { soon([400, 1000]) })
  document.addEventListener('focusout', function () { setTimeout(function () { if (!typing()) fresh() }, 0) })
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'visible') { tries = 0; soon([300, 1000]) } })
  window.addEventListener('pageshow', fresh)
  // Tapping a tab while typing: close the keyboard before the page changes, then check
  document.addEventListener('pointerdown', function (e) {
    var t = e.target
    if (t && t.closest && t.closest('.tabbar') && typing()) document.activeElement.blur()
  }, true)
  document.addEventListener('click', function (e) {
    var t = e.target
    if (t && t.closest && t.closest('.tabbar')) fresh()
  }, true)
  // Anything missed: check when a touch ends (cheap, at most once a second)
  var last = 0
  document.addEventListener('touchend', function () {
    var now = Date.now()
    if (now - last < 1000) return
    last = now
    soon([250])
  }, { passive: true })
  soon([500, 2000])
})()
