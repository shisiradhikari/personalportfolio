import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

declare module 'vue-router' {
  interface RouteMeta {
    title?: string
    admin?: boolean
  }
}

const router = createRouter({
  history: createWebHistory(),
  scrollBehavior(to, from, saved) {
    if (saved) return saved
    if (to.hash) return { el: to.hash }
    if (to.path !== from.path) return { top: 0 }
  },
  routes: [
    {
      path: '/',
      component: () => import('@/layouts/PublicLayout.vue'),
      children: [
        { path: '', name: 'about', component: () => import('@/views/AboutView.vue'), meta: { title: 'About' } },
        { path: 'posts', name: 'posts', component: () => import('@/views/PostsView.vue'), meta: { title: 'Posts' } },
        // The article view sets its own title once the post has loaded.
        { path: 'posts/:slug', name: 'post', component: () => import('@/views/PostView.vue'), props: true },
        {
          path: ':path(.*)*',
          name: 'not-found',
          component: () => import('@/views/NotFoundView.vue'),
          meta: { title: 'Page not found' },
        },
      ],
    },
    {
      path: '/admin/login',
      name: 'login',
      component: () => import('@/views/admin/LoginView.vue'),
      meta: { title: 'Admin sign in' },
    },
    {
      path: '/admin',
      meta: { admin: true },
      children: [
        { path: '', name: 'admin', component: () => import('@/views/admin/DashboardView.vue'), meta: { title: 'Manage posts' } },
        {
          path: 'subscribers',
          name: 'admin-subscribers',
          component: () => import('@/views/admin/SubscribersView.vue'),
          meta: { title: 'Subscribers' },
        },
        {
          path: 'profile',
          name: 'admin-profile',
          component: () => import('@/views/admin/ProfileEditorView.vue'),
          meta: { title: 'Edit profile' },
        },
        {
          path: 'posts/new',
          name: 'admin-new-post',
          component: () => import('@/views/admin/PostEditorView.vue'),
          meta: { title: 'New post' },
        },
        {
          path: 'posts/:id',
          name: 'admin-edit-post',
          component: () => import('@/views/admin/PostEditorView.vue'),
          props: true,
          meta: { title: 'Edit post' },
        },
      ],
    },
  ],
})

// Convenience only: the API checks the token on every admin request.
router.beforeEach(async (to) => {
  if (!to.meta.admin && to.name !== 'login') return
  const auth = useAuthStore()
  await auth.restore()
  if (to.meta.admin && !auth.user) return { name: 'login', query: { next: to.fullPath } }
  if (to.name === 'login' && auth.user) return { name: 'admin' }
})

export const setTitle = (title: string) => {
  document.title = `${title} — Shisir Adhikari`
}

router.afterEach((to) => {
  if (to.meta.title) setTitle(to.meta.title)
})

export default router
