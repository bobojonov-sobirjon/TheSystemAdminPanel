// Counts user-initiated requests so the thin top bar knows when to show.
// Background polling must not use it, otherwise the bar would flash every few seconds.
let active = 0
const listeners = new Set()

function emit() {
  listeners.forEach((listener) => listener())
}

export function beginProgress() {
  let finished = false
  active += 1
  emit()
  return () => {
    if (finished) return
    finished = true
    active -= 1
    emit()
  }
}

export function subscribeProgress(listener) {
  listeners.add(listener)
  return () => listeners.delete(listener)
}

export function isProgressActive() {
  return active > 0
}
