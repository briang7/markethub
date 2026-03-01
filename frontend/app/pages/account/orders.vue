<script setup lang="ts">
// TODO: Wire up with actual GraphQL query via villus
// import { useQuery } from 'villus'
// import { MY_ORDERS_QUERY } from '~/graphql/queries/orders'

const isLoading = ref(true)
const expandedOrder = ref<string | null>(null)

interface OrderItem {
  id: string
  name: string
  quantity: number
  price: number
  imageUrl: string
}

interface Order {
  id: string
  orderNumber: string
  date: string
  status: 'pending' | 'processing' | 'shipped' | 'delivered' | 'cancelled'
  total: number
  itemCount: number
  items: OrderItem[]
  trackingNumber?: string
  shippingAddress: string
}

const orders = ref<Order[]>([])

const statusConfig: Record<string, { color: string; icon: string }> = {
  pending: { color: 'warning', icon: 'i-heroicons-clock' },
  processing: { color: 'info', icon: 'i-heroicons-arrow-path' },
  shipped: { color: 'primary', icon: 'i-heroicons-truck' },
  delivered: { color: 'success', icon: 'i-heroicons-check-circle' },
  cancelled: { color: 'error', icon: 'i-heroicons-x-circle' },
}

async function fetchOrders() {
  isLoading.value = true
  // TODO: Replace with actual GraphQL query
  await new Promise(resolve => setTimeout(resolve, 800))

  orders.value = [
    {
      id: 'o1',
      orderNumber: 'MH-2026-001',
      date: '2026-02-28',
      status: 'shipped',
      total: 249.98,
      itemCount: 2,
      trackingNumber: '1Z999AA10123456784',
      shippingAddress: '123 Main St, New York, NY 10001',
      items: [
        { id: 'oi1', name: 'Wireless Headphones Pro', quantity: 1, price: 199.99, imageUrl: 'https://picsum.photos/seed/oi1/100/100' },
        { id: 'oi2', name: 'USB-C Cable Pack', quantity: 1, price: 49.99, imageUrl: 'https://picsum.photos/seed/oi2/100/100' },
      ],
    },
    {
      id: 'o2',
      orderNumber: 'MH-2026-002',
      date: '2026-02-20',
      status: 'delivered',
      total: 89.99,
      itemCount: 1,
      shippingAddress: '123 Main St, New York, NY 10001',
      items: [
        { id: 'oi3', name: 'Organic Cotton T-Shirt', quantity: 2, price: 34.99, imageUrl: 'https://picsum.photos/seed/oi3/100/100' },
      ],
    },
    {
      id: 'o3',
      orderNumber: 'MH-2026-003',
      date: '2026-02-10',
      status: 'processing',
      total: 149.99,
      itemCount: 1,
      shippingAddress: '456 Oak Ave, San Francisco, CA 94102',
      items: [
        { id: 'oi4', name: 'Smart Home Hub', quantity: 1, price: 149.99, imageUrl: 'https://picsum.photos/seed/oi4/100/100' },
      ],
    },
    {
      id: 'o4',
      orderNumber: 'MH-2026-004',
      date: '2026-01-15',
      status: 'cancelled',
      total: 59.99,
      itemCount: 1,
      shippingAddress: '123 Main St, New York, NY 10001',
      items: [
        { id: 'oi5', name: 'Leather Wallet', quantity: 1, price: 59.99, imageUrl: 'https://picsum.photos/seed/oi5/100/100' },
      ],
    },
    {
      id: 'o5',
      orderNumber: 'MH-2025-042',
      date: '2025-12-20',
      status: 'delivered',
      total: 324.97,
      itemCount: 3,
      shippingAddress: '123 Main St, New York, NY 10001',
      items: [
        { id: 'oi6', name: 'Bluetooth Speaker', quantity: 1, price: 79.99, imageUrl: 'https://picsum.photos/seed/oi6/100/100' },
        { id: 'oi7', name: 'Phone Case', quantity: 2, price: 24.99, imageUrl: 'https://picsum.photos/seed/oi7/100/100' },
        { id: 'oi8', name: 'Desk Lamp', quantity: 1, price: 195.00, imageUrl: 'https://picsum.photos/seed/oi8/100/100' },
      ],
    },
  ]

  isLoading.value = false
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
              :key="item.id"
              :src="item.imageUrl"
              :alt="item.name"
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
              {{ formatDate(order.date) }} &middot; {{ order.itemCount }} item(s)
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
                  :key="item.id"
                  class="flex items-center gap-3 p-3 rounded-xl bg-gray-50 dark:bg-gray-900"
                >
                  <img :src="item.imageUrl" :alt="item.name" class="w-14 h-14 rounded-lg object-cover">
                  <div class="flex-1 min-w-0">
                    <p class="font-medium text-gray-900 dark:text-white text-sm">{{ item.name }}</p>
                    <p class="text-xs text-gray-500">Qty: {{ item.quantity }}</p>
                  </div>
                  <span class="font-semibold text-gray-900 dark:text-white text-sm">
                    {{ formatPrice(item.price * item.quantity) }}
                  </span>
                </div>
              </div>

              <!-- Details row -->
              <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 text-sm">
                <div>
                  <p class="text-gray-500 mb-1">Shipping Address</p>
                  <p class="text-gray-900 dark:text-white">{{ order.shippingAddress }}</p>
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
