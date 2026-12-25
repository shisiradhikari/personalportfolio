import '@fontsource/merriweather-sans/400.css'
import '@fontsource/merriweather-sans/600.css'
import '@fontsource/merriweather-sans/700.css'
import '@fontsource-variable/newsreader'
import '@fontsource-variable/newsreader/wght-italic.css'
import '@fontsource/source-code-pro/500.css'
import './assets/main.css'

import { createPinia } from 'pinia'
import { createApp } from 'vue'
import { setSessionExpiredHandler } from './api/client'
import App from './App.vue'
import router from './router'
import { useAuthStore } from './stores/auth'

const app = createApp(App).use(createPinia())

setSessionExpiredHandler(() => {
  useAuthStore().clear()
  void router.push({ name: 'login', query: { next: router.currentRoute.value.fullPath } })
})

app.use(router).mount('#app')
