import { useAuthStore } from '~/stores/auth'
import { useCartStore } from '~/stores/cart'

export default defineNuxtPlugin(async () => {
  const authStore = useAuthStore()
  const cartStore = useCartStore()

  await authStore.init()

  if (authStore.isAuthenticated) {
    // Sync any guest cart items to the server, then fetch the merged cart
    await cartStore.syncGuestCart()
    await cartStore.fetchCart()
  } else {
    // Load guest cart from localStorage
    cartStore.fetchCart()
  }
})
