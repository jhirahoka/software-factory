/* @ds-bundle: {"format":4,"namespace":"Nippi","components":[{"name":"Button"},{"name":"Card"},{"name":"Badge"},{"name":"Input"}]} */
(function () {
  var R = window.React;
  function h() { return R ? R.createElement.apply(R, arguments) : null; }
  function cx() { return Array.prototype.filter.call(arguments, Boolean).join(" "); }
  function omit(o, keys) { var r = {}; for (var k in o) if (Object.prototype.hasOwnProperty.call(o, k) && keys.indexOf(k) < 0) r[k] = o[k]; return r; }

  function Button(p) {
    p = p || {};
    var v = p.variant || "primary", s = p.size || "md";
    var rest = omit(p, ["variant", "size", "className", "children"]);
    rest.className = cx("nx-btn", "nx-btn--" + v, s !== "md" && "nx-btn--" + s, p.className);
    return h("button", rest, p.children);
  }

  function Card(p) {
    p = p || {};
    var rest = omit(p, ["eyebrow", "title", "featured", "actions", "className", "children"]);
    rest.className = cx("nx-card", p.featured && "nx-card--featured", p.className);
    return h("article", rest,
      p.eyebrow ? h("p", { className: "nx-card__eyebrow" }, p.eyebrow) : null,
      p.title ? h("h3", { className: "nx-card__title" }, p.title) : null,
      p.children ? h("p", { className: "nx-card__body" }, p.children) : null,
      p.actions ? h("div", { className: "nx-card__actions" }, p.actions) : null);
  }

  function Badge(p) {
    p = p || {};
    return h("span", { className: cx("nx-badge", "nx-badge--" + (p.tone || "violet"), p.className) }, p.children);
  }

  function Input(p) {
    p = p || {};
    var rest = omit(p, ["label", "hint", "error", "className"]);
    rest.className = cx("nx-input", p.className);
    if (p.error) rest["aria-invalid"] = "true";
    return h("label", { className: "nx-field" },
      p.label ? h("span", { className: "nx-field__label" }, p.label) : null,
      h("input", rest),
      p.error ? h("span", { className: "nx-field__error" }, p.error)
        : p.hint ? h("span", { className: "nx-field__hint" }, p.hint) : null);
  }

  window.Nippi = window.Nippi || {};
  window.Nippi.Button = Button;
  window.Nippi.Card = Card;
  window.Nippi.Badge = Badge;
  window.Nippi.Input = Input;
})();
