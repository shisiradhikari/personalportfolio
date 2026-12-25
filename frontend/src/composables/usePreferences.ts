import { ref } from 'vue'

const root = document.documentElement

const isDark = ref(root.classList.contains('dark'))
const isWide = ref(false)
const fontStep = ref(0)

function toggleDark() {
  isDark.value = !isDark.value
  root.classList.toggle('dark', isDark.value)
  try {
    localStorage.setItem('shisir-theme', isDark.value ? 'dark' : 'light')
  } catch {
    // Storage can be blocked; the choice then lasts until reload.
  }
}

function changeFont(delta: number) {
  fontStep.value = Math.min(2, Math.max(-1, fontStep.value + delta))
  root.style.setProperty('--reading-step', `${fontStep.value * 2}px`)
}

export function usePreferences() {
  return { isDark, isWide, fontStep, toggleDark, changeFont }
}
