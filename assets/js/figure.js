// Turns ![alt](image.png "caption") into a picture with a caption under it.
// Pictures without the "caption" part are not changed.
document.querySelectorAll('.t-body img[title], .rx-body img[title]').forEach(function (img) {
  var text = img.getAttribute('title').trim();
  if (!text) return;
  img.removeAttribute('title'); // stop the hover tooltip

  // If the picture is a link, move the link together with the picture
  var node = img.parentElement.tagName === 'A' ? img.parentElement : img;

  // If the picture is alone in its <p>, replace the whole <p>
  var p = node.parentElement;
  var alone = p.tagName === 'P' && p.textContent.trim() === '';
  var target = alone ? p : node;

  var fig = document.createElement('figure');
  fig.className = 'fig';
  var cap = document.createElement('figcaption');
  // $$...$$ in a caption shows as inline math
  cap.textContent = text.replace(/\$\$(.+?)\$\$/g, '\\($1\\)');

  target.parentNode.insertBefore(fig, target);
  fig.appendChild(node);
  fig.appendChild(cap);
  if (alone) p.remove();
});