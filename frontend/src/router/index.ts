import { createRouter, createWebHistory } from 'vue-router'
import FormatterPage from '@/pages/FormatterPage.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'formatter',
      component: FormatterPage,
    },
  ],
})

export default router
