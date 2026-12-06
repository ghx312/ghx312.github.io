// Adds a header bar (language label, optional file name, copy button)
// to every fenced code block that Jekyll/Rouge renders.
//
// Optional file name: put this line directly under the closing ```
//   {: data-file="solve.py"}
(function () {
  var NAMES = {
    py: 'python', python: 'python', sage: 'sage',
    c: 'c', cpp: 'c++', 'c++': 'c++', cc: 'c++',
    js: 'javascript', javascript: 'javascript', ts: 'typescript',
    sh: 'bash', bash: 'bash', shell: 'shell', console: 'shell', zsh: 'zsh',
    asm: 'asm', nasm: 'asm', gas: 'asm',
    rs: 'rust', rust: 'rust', go: 'go', java: 'java',
    html: 'html', css: 'css', json: 'json', yaml: 'yaml', yml: 'yaml',
    md: 'markdown', markdown: 'markdown', sql: 'sql', diff: 'diff',
    plaintext: 'text', text: 'text', txt: 'text'
  };

  function langOf(el) {
    var m = (el.className || '').match(/language-([\w+#-]+)/);
    if (!m) {
      var code = el.querySelector('code[data-lang]');
      return code ? code.getAttribute('data-lang') : 'text';
    }
    return NAMES[m[1].toLowerCase()] || m[1];
  }

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand('copy'); resolve(); } catch (e) { reject(e); }
      document.body.removeChild(ta);
    });
  }

  function build(block) {
    if (block.querySelector('.cb-head')) return;
    var pre = block.querySelector('pre');
    if (!pre) return;

    var head = document.createElement('div');
    head.className = 'cb-head';

    var lang = document.createElement('span');
    lang.className = 'cb-lang';
    lang.textContent = langOf(block);
    head.appendChild(lang);

    var fileName = block.getAttribute('data-file');
    if (fileName) {
      var file = document.createElement('span');
      file.className = 'cb-file';
      file.textContent = fileName;
      head.appendChild(file);
    }

    var btn = document.createElement('button');
    btn.className = 'cb-copy';
    btn.type = 'button';
    btn.textContent = 'copy';
    btn.addEventListener('click', function () {
      var text = pre.innerText.replace(/\n$/, '');
      copyText(text).then(function () {
        btn.textContent = 'copied';
        btn.classList.add('done');
        setTimeout(function () {
          btn.textContent = 'copy';
          btn.classList.remove('done');
        }, 1500);
      });
    });
    head.appendChild(btn);

    block.insertBefore(head, block.firstChild);
  }

  function init() {
    document
      .querySelectorAll('.t-body div.highlighter-rouge, .t-body figure.highlight')
      .forEach(build);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();