export function notifyFormsChanged() {
  window.dispatchEvent(new CustomEvent('the-system-forms-change'))
}
