<script setup lang="ts">
import { useCartStore } from '~/stores/cart'

const cartStore = useCartStore()

const drawerOpen = computed({
  get: () => cartStore.isOpen,
  set: (val: boolean) => {
    if (val) cartStore.openDrawer()
    else cartStore.closeDrawer()
  },
})

function formatPrice(val: number) {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(val)
}
</script>

<template>
  <USlideover v-model:open="drawerOpen" title="Shopping Cart" description="Review your items before checkout">
    <template #body>
      <!-- Empty state -->
      <div v-if="cartStore.items.length === 0" class="flex flex-col items-center justify-center py-16 text-center">
        <div class="w-20 h-20 rounded-full bg-gray-100 dark:bg-gray-800 flex items-center justify-center mb-4">
          <UIcon name="i-heroicons-shopping-cart" class="w-10 h-10 text-gray-400" />
        </div>
        <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">Your cart is empty</h3>
        <p class="text-sm text-gray-500 mb-6">Browse products and add items to get started.</p>
        <UButton label="Browse Products" to="/products" variant="solid" @click="cartStore.closeDrawer()" />
      </div>

      <!-- Cart items -->
      <div v-else class="space-y-4">
        <TransitionGroup name="cart-item" tag="div" class="space-y-3">
          <div
            v-for="item in cartStore.items"
            :key="item.productId"
            class="flex gap-3 p-3 rounded-xl bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-800"
          >
            <img
              :src="item.productImage"
              :alt="item.productName"
              class="w-16 h-16 rounded-lg object-cover flex-shrink-0"
            >
            <div class="flex-1 min-w-0">
              <h4 class="text-sm font-medium text-gray-900 dark:text-white truncate">
                {{ item.productName }}
              </h4>
              <p v-if="item.variantName" class="text-xs text-gray-500 mb-2">{{ item.variantName }}</p>
              <div class="flex items-center justify-between">
                <div class="flex items-center gap-1">
                  <UButton
                    icon="i-heroicons-minus"
                    size="xs"
                    variant="outline"
                    :disabled="item.quantity <= 1"
                    @click="cartStore.updateQuantity(item.productId, item.quantity - 1, item.variantName)"
                  />
                  <span class="w-8 text-center text-sm font-medium">{{ item.quantity }}</span>
                  <UButton
                    icon="i-heroicons-plus"
                    size="xs"
                    variant="outline"
                    :disabled="item.quantity >= item.stock"
                    @click="cartStore.updateQuantity(item.productId, item.quantity + 1, item.variantName)"
                  />
                </div>
                <span class="text-sm font-semibold text-gray-900 dark:text-white">
                  {{ formatPrice(item.price * item.quantity) }}
                </span>
              </div>
            </div>
            <button
              class="self-start text-gray-400 hover:text-red-500 transition-colors p-1"
              @click="cartStore.removeFromCart(item.productId, item.variantName)"
            >
              <UIcon name="i-heroicons-x-mark" class="w-4 h-4" />
            </button>
          </div>
        </TransitionGroup>
      </div>
    </template>

    <template #footer>
      <div v-if="cartStore.items.length > 0" class="space-y-4">
        <div class="flex items-center justify-between text-base font-semibold text-gray-900 dark:text-white">
          <span>Subtotal ({{ cartStore.itemCount }} items)</span>
          <span>{{ formatPrice(cartStore.subtotal) }}</span>
        </div>
        <p class="text-xs text-gray-500">Shipping and taxes calculated at checkout.</p>
        <UButton
          label="Proceed to Checkout"
          to="/checkout"
          color="primary"
          variant="solid"
          block
          size="lg"
          icon="i-heroicons-lock-closed"
          @click="cartStore.closeDrawer()"
        />
        <UButton
          label="View Cart"
          to="/cart"
          variant="outline"
          block
          @click="cartStore.closeDrawer()"
        />
      </div>
    </template>
  </USlideover>
</template>

<style scoped>
.cart-item-enter-active,
.cart-item-leave-active {
  transition: all 0.3s ease;
}
.cart-item-enter-from {
  opacity: 0;
  transform: translateX(30px);
}
.cart-item-leave-to {
  opacity: 0;
  transform: translateX(-30px);
}
.cart-item-move {
  transition: transform 0.3s ease;
}
</style>
