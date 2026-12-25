try {
  if (localStorage.getItem('shisir-theme') === 'dark') document.documentElement.classList.add('dark')
} catch (e) {
  // Storage can be blocked; the light theme is used.
}
