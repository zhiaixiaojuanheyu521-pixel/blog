/* ==========================================================
   点击水墨涟漪特效
   在鼠标点击处晕开一团淡墨，慢慢扩散、变淡、消失
   ========================================================== */
(function () {
  'use strict';

  // 尊重系统「减少动态效果」设置
  try {
    if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  } catch (e) {}

  var MAX = 12;            // 同时存在的墨点上限，防止狂点卡顿
  var alive = 0;

  function spawn(x, y, isHalo) {
    if (alive >= MAX) return;
    var el = document.createElement('span');
    el.className = 'ink-ripple' + (isHalo ? ' ink-ripple--halo' : '');
    el.style.left = x + 'px';
    el.style.top = y + 'px';
    // 随机旋转 + 随机扩散半径，让每一团墨长得都不一样
    el.style.setProperty('--r', (Math.random() * 360).toFixed(0) + 'deg');
    el.style.setProperty('--s', (isHalo ? 34 + Math.random() * 12
                                        : 20 + Math.random() * 12).toFixed(0));
    document.body.appendChild(el);
    alive++;
    var ms = isHalo ? 1500 : 950;
    setTimeout(function () {
      if (el.parentNode) el.parentNode.removeChild(el);
      alive--;
    }, ms + 60);
  }

  document.addEventListener('click', function (e) {
    // 在输入框里点击、或正在选中文字时不触发
    var t = e.target;
    if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.isContentEditable)) return;
    if (window.getSelection && String(window.getSelection()).length > 0) return;

    spawn(e.clientX, e.clientY, false);
    setTimeout(function () { spawn(e.clientX, e.clientY, true); }, 60);
  }, { passive: true });
})();
