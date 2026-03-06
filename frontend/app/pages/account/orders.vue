<script setup lang="ts">
import { MY_ORDERS_QUERY } from '~/graphql/queries'
import { useAuthStore } from '~/stores/auth'

const config = useRuntimeConfig()
const authStore = useAuthStore()
const isLoading = ref(true)
const expandedOrder = ref<string | null>(null)

interface OrderItem {
  productId: string
  productName: string
  productImage: string
  variantName: string
  quantity: number
  price: number
  total: number
}

interface Order {
  id: string
  orderNumber: string
  items: OrderItem[]
  subtotal: number
  shippingCost: number
  tax: number
  total: number
  status: string
  shippingAddress: {
    firstName: string
    lastName: string
    street: string
    city: string
    state: string
    zipCode: string
    country: string
    phone: string
  } | null
  trackingNumber: string
  createdAt: string
}

const orders = ref<Order[]>([])

const statusConfig: Record<string, { color: string; icon: string }> = {
  pending: { color: 'warning', icon: 'i-heroicons-clock' },
  paid: { color: 'info', icon: 'i-heroicons-check' },
  processing: { color: 'info', icon: 'i-heroicons-arrow-path' },
  shipped: { color: 'primary', icon: 'i-heroicons-truck' },
  delivered: { color: 'success', icon: 'i-heroicons-check-circle' },
  cancelled: { color: 'error', icon: 'i-heroicons-x-circle' },
  refunded: { color: 'gray', icon: 'i-heroicons-receipt-refund' },
}

async function fetchOrders() {
  isLoading.value = true
  try {
    const headers: Record<string, string> = { 'Content-Type': 'application/json' }
    if (authStore.accessToken) {
      headers.Authorization = `Bearer ${authStore.accessToken}`
    }

    const res = await $fetch<any>(config.public.graphqlUrl as string, {
      method: 'POST',
      headers,
      body: { query: MY_ORDERS_QUERY },
    })

    if (res.data?.myOrders) {
      orders.value = res.data.myOrders
    }
  } catch {
    // Handle error silently
  } finally {
    isLoading.value = false
  }
}

function toggleOrder(orderId: string) {
  expandedOrder.value = expandedOrder.value === orderId ? null : orderId
}

function formatPrice(val: number) {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(val)
}

function formatDate(d: string) {
  return new Date(d).toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric' })
}

function formatAddress(addr: Order['shippingAddress']) {
  if (!addr) return 'N/A'
  return `${addr.street}, ${addr.city}, ${addr.state} ${addr.zipCode}`
}

onMounted(() => {
  fetchOrders()
})
</script>

<template>
  <div class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
    <!-- Header -->
    <div class="flex items-center justify-between mb-8">
      <div>
        <h1 class="text-3xl font-bold text-gray-900 dark:text-white">Order History</h1>
        <p class="text-gray-500 mt-1">Track and manage your past orders</p>
      </div>
      <UButton label="Back to Account" to="/account" variant="outline" icon="i-heroicons-arrow-left" />
    </div>

    <!-- Loading skeleton -->
    <div v-if="isLoading" class="space-y-4">
      <div
        v-for="n in 4"
        :key="n"
        class="rounded-2xl border border-gray-200 dark:border-gray-800 p-6"
      >
        <div class="flex items-center justify-between mb-4">
          <div class="space-y-2">
            <USkeleton class="h-5 w-32" />
            <USkeleton class="h-4 w-24" />
          </div>
          <USkeleton class="h-6 w-20 rounded-full" />
        </div>
        <div class="flex items-center gap-3">
          <USkeleton class="w-12 h-12 rounded-lg" />
          <USkeleton class="h-4 w-48" />
        </div>
      </div>
    </div>

    <!-- Empty state -->
    <div v-else-if="orders.length === 0" class="text-center py-20">
      <div class="w-20 h-20 rounded-full bg-gray-100 dark:bg-gray-800 flex items-center justify-center mx-auto mb-4">
        <UIcon name="i-heroicons-clipboard-document-list" class="w-10 h-10 text-gray-400" />
      </div>
      <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">No orders yet</h3>
      <p class="text-gray-500 mb-6">When you place an order, it will appear here.</p>
      <UButton label="Start Shopping" to="/products" icon="i-heroicons-arrow-right" trailing />
    </div>

    <!-- Orders list -->
    <div v-else class="space-y-4">
      <div
        v-for="order in orders"
        :key="order.id"
        class="rounded-2xl border border-gray-200 dark:border-gray-800 overflow-hidden transition-all duration-200 hover:shadow-md"
      >
        <!-- Order header (clickable) -->
        <button
          class="w-full p-5 flex items-center gap-4 text-left hover:bg-gray-50 dark:hover:bg-gray-900/50 transition-colors"
          @click="toggleOrder(order.id)"
        >
          <!-- Order thumbnails -->
          <div class="flex -space-x-2 flex-shrink-0">
            <img
              v-for="item in order.items.slice(0, 3)"
              :key="item.productId"
              :src="item.productImage || `https://picsum.photos/seed/${item.productId}/100/100`"
              :alt="item.productName"
              class="w-10 h-10 rounded-lg border-2 border-white dark:border-gray-900 object-cover"
            >
            <div
              v-if="order.items.length > 3"
              class="w-10 h-10 rounded-lg border-2 border-white dark:border-gray-900 bg-gray-200 dark:bg-gray-700 flex items-center justify-center text-xs font-medium text-gray-600 dark:text-gray-300"
            >
              +{{ order.items.length - 3 }}
            </div>
          </div>

          <!-- Order info -->
          <div class="flex-1 min-w-0">
            <div class="flex items-center gap-3 mb-1">
              <span class="font-semibold text-gray-900 dark:text-white">{{ order.orderNumber }}</span>
              <UBadge
                :color="(statusConfig[order.status]?.color as any) || 'gray'"
                variant="subtle"
                size="sm"
              >
                <UIcon :name="statusConfig[order.status]?.icon || 'i-heroicons-question-mark-circle'" class="w-3 h-3 mr-1" />
                {{ order.status.charAt(0).toUpperCase() + order.status.slice(1) }}
              </UBadge>
            </div>
            <p class="text-sm text-gray-500">
              {{ formatDate(order.createdAt) }} &middot; {{ order.items.length }} item(s)
            </p>
          </div>

          <!-- Total and chevron -->
          <div class="text-right flex-shrink-0">
            <p class="font-bold text-gray-900 dark:text-white">{{ formatPrice(order.total) }}</p>
          </div>
          <UIcon
            name="i-heroicons-chevron-down"
            class="w-5 h-5 text-gray-400 transition-transform duration-200 flex-shrink-0"
            :class="expandedOrder === order.id && 'rotate-180'"
          />
        </button>

        <!-- Expanded details -->
        <Transition
          enter-active-class="transition-all duration-300 ease-out"
          enter-from-class="max-h-0 opacity-0"
          enter-to-class="max-h-[600px] opacity-100"
          leave-active-class="transition-all duration-200 ease-in"
          leave-from-class="max-h-[600px] opacity-100"
          leave-to-class="max-h-0 opacity-0"
        >
          <div v-if="expandedOrder === order.id" class="overflow-hidden">
            <div class="border-t border-gray-200 dark:border-gray-800 p-5 space-y-4">
              <!-- Items -->
              <div class="space-y-3">
                <h4 class="text-sm font-semibold text-gray-900 dark:text-white">Items</h4>
                <div
                  v-for="item in order.items"
                  :key="item.productId"
                  class="flex items-center gap-3 p-3 rounded-xl bg-gray-50 dark:bg-gray-900"
                >
                  <img :src="item.productImage || `https://picsum.photos/seed/${item.productId}/100/100`" :alt="item.productName" class="w-14 h-14 rounded-lg object-cover">
                  <div class="flex-1 min-w-0">
                    <p class="font-medium text-gray-900 dark:text-white text-sm">{{ item.productName }}</p>
                    <p class="text-xs text-gray-500">Qty: {{ item.quantity }}{{ item.variantName ? ` - ${item.variantName}` : '' }}</p>
                  </div>
                  <span class="font-semibold text-gray-900 dark:text-white text-sm">
                    {{ formatPrice(item.total) }}
                  </span>
                </div>
              </div>

              <!-- Details row -->
              <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 text-sm">
                <div>
                  <p class="text-gray-500 mb-1">Shipping Address</p>
                  <p class="text-gray-900 dark:text-white">{{ formatAddress(order.shippingAddress) }}</p>
                </div>
                <div v-if="order.trackingNumber">
                  <p class="text-gray-500 mb-1">Tracking Number</p>
                  <p class="text-primary font-medium">{{ order.trackingNumber }}</p>
                </div>
              </div>

              <!-- Actions -->
              <div class="flex items-center gap-2 pt-2 border-t border-gray-200 dark:border-gray-800">
                <UButton
                  v-if="order.status === 'shipped'"
                  label="Track Order"
                  variant="outline"
                  size="sm"
                  icon="i-heroicons-truck"
                />
                <UButton
                  v-if="order.status === 'delivered'"
                  label="Write Review"
                  variant="outline"
                  size="sm"
                  icon="i-heroicons-star"
                />
                <UButton
                  v-if="order.status === 'delivered'"
                  label="Buy Again"
                  variant="solid"
                  size="sm"
                  icon="i-heroicons-arrow-path"
                />
                <UButton
                  v-if="order.status === 'pending' || order.status === 'processing'"
                  label="Cancel Order"
                  variant="ghost"
                  color="error"
                  size="sm"
                  icon="i-heroicons-x-mark"
                />
              </div>
            </div>
          </div>
        </Transition>
      </div>
    </div>
  </div>
</template>
