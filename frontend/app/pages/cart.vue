<script setup lang="ts">
import { useCartStore } from '~/stores/cart'

const cartStore = useCartStore()

function formatPrice(val: number) {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(val)
}

const shipping = computed(() => (cartStore.subtotal > 75 ? 0 : 9.99))
const tax = computed(() => Math.round(cartStore.subtotal * 0.08 * 100) / 100)
const total = computed(() => cartStore.subtotal + shipping.value + tax.value)
</script>

<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
    <h1 class="text-3xl font-bold text-gray-900 dark:text-white mb-8">Shopping Cart</h1>

    <!-- Empty cart -->
    <div v-if="cartStore.items.length === 0" class="text-center py-20">
      <div class="w-24 h-24 rounded-full bg-gray-100 dark:bg-gray-800 flex items-center justify-center mx-auto mb-6 animate-bounce-gentle">
        <UIcon name="i-heroicons-shopping-cart" class="w-12 h-12 text-gray-400" />
      </div>
      <h2 class="text-2xl font-semibold text-gray-900 dark:text-white mb-3">Your cart is empty</h2>
      <p class="text-gray-500 mb-8 max-w-md mx-auto">
        Looks like you haven't added anything to your cart yet. Start browsing to find amazing products!
      </p>
      <UButton label="Start Shopping" to="/products" size="lg" icon="i-heroicons-arrow-right" trailing />
    </div>

    <!-- Cart with items -->
    <div v-else class="grid grid-cols-1 lg:grid-cols-3 gap-8">
      <!-- Items list -->
      <div class="lg:col-span-2 space-y-4">
        <div class="flex items-center justify-between mb-4">
          <span class="text-sm text-gray-500">{{ cartStore.itemCount }} item(s) in your cart</span>
          <UButton
            label="Clear Cart"
            variant="ghost"
            color="error"
            size="sm"
            icon="i-heroicons-trash"
            @click="cartStore.clearCart()"
          />
        </div>

        <TransitionGroup name="cart-item" tag="div" class="space-y-4">
          <div
            v-for="item in cartStore.items"
            :key="item.productId"
            class="flex gap-4 p-4 rounded-2xl bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 hover:shadow-md transition-shadow"
          >
            <!-- Image -->
            <NuxtLink :to="`/products/${item.productId}`" class="flex-shrink-0">
              <img
                :src="item.productImage"
                :alt="item.productName"
                class="w-24 h-24 sm:w-32 sm:h-32 rounded-xl object-cover"
              >
            </NuxtLink>

            <!-- Details -->
            <div class="flex-1 min-w-0 flex flex-col justify-between">
              <div>
                <NuxtLink :to="`/products/${item.productId}`" class="block">
                  <h3 class="font-semibold text-gray-900 dark:text-white hover:text-primary transition-colors">
                    {{ item.productName }}
                  </h3>
                </NuxtLink>
                <p v-if="item.variantName" class="text-sm text-gray-500 mt-0.5">{{ item.variantName }}</p>
                <p class="text-lg font-bold text-gray-900 dark:text-white mt-2">
                  {{ formatPrice(item.price) }}
                </p>
              </div>

              <div class="flex items-center justify-between mt-3">
                <!-- Quantity controls -->
                <div class="flex items-center border border-gray-200 dark:border-gray-700 rounded-xl overflow-hidden">
                  <button
                    class="px-3 py-1.5 hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors disabled:opacity-40"
                    :disabled="item.quantity <= 1"
                    @click="cartStore.updateQuantity(item.productId, item.quantity - 1, item.variantName)"
                  >
                    <UIcon name="i-heroicons-minus" class="w-4 h-4" />
                  </button>
                  <span class="px-4 py-1.5 text-center min-w-[3rem] text-sm font-semibold border-x border-gray-200 dark:border-gray-700">
                    {{ item.quantity }}
                  </span>
                  <button
                    class="px-3 py-1.5 hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors"
                    @click="cartStore.updateQuantity(item.productId, item.quantity + 1, item.variantName)"
                  >
                    <UIcon name="i-heroicons-plus" class="w-4 h-4" />
                  </button>
                </div>

                <div class="flex items-center gap-3">
                  <span class="text-lg font-bold text-primary">
                    {{ formatPrice(item.price * item.quantity) }}
                  </span>
                  <button
                    class="text-gray-400 hover:text-red-500 transition-colors p-1.5 rounded-lg hover:bg-red-50 dark:hover:bg-red-950"
                    @click="cartStore.removeFromCart(item.productId, item.variantName)"
                  >
                    <UIcon name="i-heroicons-trash" class="w-5 h-5" />
                  </button>
                </div>
              </div>
            </div>
          </div>
        </TransitionGroup>
      </div>

      <!-- Order summary -->
      <div class="lg:col-span-1">
        <div class="sticky top-24 rounded-2xl bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-800 p-6 space-y-4">
          <h2 class="text-lg font-semibold text-gray-900 dark:text-white">Order Summary</h2>

          <div class="space-y-3 text-sm">
            <div class="flex justify-between text-gray-600 dark:text-gray-400">
              <span>Subtotal ({{ cartStore.itemCount }} items)</span>
              <span>{{ formatPrice(cartStore.subtotal) }}</span>
            </div>
            <div class="flex justify-between text-gray-600 dark:text-gray-400">
              <span>Shipping</span>
              <span :class="shipping === 0 ? 'text-green-600 font-medium' : ''">
                {{ shipping === 0 ? 'FREE' : formatPrice(shipping) }}
              </span>
            </div>
            <div class="flex justify-between text-gray-600 dark:text-gray-400">
              <span>Estimated Tax</span>
              <span>{{ formatPrice(tax) }}</span>
            </div>

            <div v-if="shipping > 0" class="text-xs text-primary">
              Add {{ formatPrice(75 - cartStore.subtotal) }} more for free shipping!
            </div>

            <div class="border-t border-gray-200 dark:border-gray-700 pt-3">
              <div class="flex justify-between text-lg font-bold text-gray-900 dark:text-white">
                <span>Total</span>
                <span>{{ formatPrice(total) }}</span>
              </div>
            </div>
          </div>

          <UButton
            label="Proceed to Checkout"
            to="/checkout"
            variant="solid"
            block
            size="lg"
            icon="i-heroicons-lock-closed"
          />

          <UButton
            label="Continue Shopping"
            to="/products"
            variant="ghost"
            block
          />

          <!-- Promo code -->
          <div class="border-t border-gray-200 dark:border-gray-700 pt-4">
            <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-2 block">Promo Code</label>
            <div class="flex gap-2">
              <UInput placeholder="Enter code" size="sm" class="flex-1" />
              <UButton label="Apply" variant="outline" size="sm" />
            </div>
          </div>

          <!-- Trust badges -->
          <div class="flex items-center justify-center gap-4 pt-4 border-t border-gray-200 dark:border-gray-700">
            <div class="flex items-center gap-1 text-xs text-gray-500">
              <UIcon name="i-heroicons-shield-check" class="w-4 h-4 text-green-500" />
              Secure
            </div>
            <div class="flex items-center gap-1 text-xs text-gray-500">
              <UIcon name="i-heroicons-arrow-path" class="w-4 h-4 text-blue-500" />
              Easy Returns
            </div>
            <div class="flex items-center gap-1 text-xs text-gray-500">
              <UIcon name="i-heroicons-truck" class="w-4 h-4 text-purple-500" />
              Fast Shipping
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.animate-bounce-gentle {
  animation: bounce-gentle 3s ease-in-out infinite;
}
@keyframes bounce-gentle {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-8px); }
}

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
  height: 0;
  margin: 0;
  padding: 0;
  overflow: hidden;
}
.cart-item-move {
  transition: transform 0.3s ease;
}
</style>
