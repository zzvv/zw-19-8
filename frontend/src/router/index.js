import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/user.js'

const routes = [
  { path: '/login', component: () => import('../views/Login.vue'), meta: { public: true } },
  {
    path: '/',
    component: () => import('../views/Layout.vue'),
    redirect: '/dashboard',
    children: [
      { path: 'dashboard', component: () => import('../views/Dashboard.vue') },
      { path: 'room-types', component: () => import('../views/RoomTypes.vue') },
      { path: 'rooms', component: () => import('../views/Rooms.vue') },
      { path: 'guests', component: () => import('../views/Guests.vue') },
      { path: 'reservations', component: () => import('../views/Reservations.vue') },
      { path: 'check-ins', component: () => import('../views/CheckIns.vue') },
      { path: 'cleaning-tasks', component: () => import('../views/CleaningTasks.vue') },
      { path: 'charges', component: () => import('../views/Charges.vue') },
      { path: 'payments', component: () => import('../views/Payments.vue') },
      { path: 'users', component: () => import('../views/Users.vue') },
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to) => {
  const store = useUserStore()
  if (!to.meta.public && !store.isLoggedIn) {
    return '/login'
  }
})

export default router
