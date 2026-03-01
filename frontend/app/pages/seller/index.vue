<script setup lang="ts">
// TODO: Wire up with actual GraphQL query via villus
// import { useQuery } from 'villus'
// import { SELLER_DASHBOARD_QUERY } from '~/graphql/queries/seller'

definePageMeta({
  layout: 'seller',
})

const isLoading = ref(true)

interface KPI {
  label: string
  value: number
  displayValue: string
  change: number
  icon: string
  color: string
}

const kpis = ref<KPI[]>([])
const recentOrders = ref<any[]>([])
const animatedValues = reactive<Record<string, number>>({})

function animateCounter(key: string, target: number, duration: number = 1500) {
  const start = 0
  const startTime = performance.now()

  function update(currentTime: number) {
    const elapsed = currentTime - startTime
    const progress = Math.min(elapsed / duration, 1)
    // Ease out cubic
    const eased = 1 - Math.pow(1 - progress, 3)
    animatedValues[key] = Math.floor(start + (target - start) * eased)

    if (progress < 1) {
      requestAnimationFrame(update)
    } else {
      animatedValues[key] = target
    }
  }

  requestAnimationFrame(update)
}

async function fetchDashboard() {
  isLoading.value = true
  // TODO: Replace with actual GraphQL query
  await new Promise(resolve => setTimeout(resolve, 800))

  kpis.value = [
    {
      label: 'Revenue',
      value: 12480,
      displayValue: '$12,480',
      change: 12.5,
      icon: 'i-heroicons-banknotes',
      color: 'bg-green-500',
    },
    {
      label: 'Orders',
      value: 156,
      displayValue: '156',
      change: 8.2,
      icon: 'i-heroicons-shopping-bag',
      color: 'bg-blue-500',
    },
    {
      label: 'Products',
      value: 24,
      displayValue: '24',
      change: 0,
      icon: 'i-heroicons-cube',
      color: 'bg-purple-500',
    },
    {
      label: 'Rating',
      value: 47,
      displayValue: '4.7',
      change: 0.3,
      icon: 'i-heroicons-star',
      color: 'bg-amber-500',
    },
  ]

  recentOrders.value = [
    { id: 'so1', orderNumber: 'MH-2026-156', customer: 'Sarah M.', product: 'Wireless Headphones Pro', total: 199.99, status: 'pending', date: '2026-03-01' },
    { id: 'so2', orderNumber: 'MH-2026-155', customer: 'James K.', product: 'Studio Monitors', total: 349.99, status: 'processing', date: '2026-02-28' },
    { id: 'so3', orderNumber: 'MH-2026-154', customer: 'Olivia P.', product: 'Bluetooth Speaker', total: 79.99, status: 'shipped', date: '2026-02-27' },
    { id: 'so4', orderNumber: 'MH-2026-153', customer: 'Michael R.', product: 'USB DAC', total: 59.99, status: 'delivered', date: '2026-02-26' },
    { id: 'so5', orderNumber: 'MH-2026-152', customer: 'Emma L.', product: 'In-Ear Monitors', total: 149.99, status: 'delivered', date: '2026-02-25' },
  ]

  isLoading.value = false

  // Animate counters after data loads
  nextTick(() => {
    kpis.value.forEach((kpi, i) => {
      setTimeout(() => {
        animateCounter(kpi.label, kpi.value)
      }, i * 150)
    })
  })
}

const statusConfig: Record<string, { color: string; icon: string }> = {
  pending: { color: 'warning', icon: 'i-heroicons-clock' },
  processing: { color: 'info', icon: 'i-heroicons-arrow-path' },
  shipped: { color: 'primary', icon: 'i-heroicons-truck' },
  delivered: { color: 'success', icon: 'i-heroicons-check-circle' },
}

function formatPrice(val: number) {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(val)
}

function formatDate(d: string) {
  return new Date(d).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
}

function formatAnimatedValue(kpi: KPI) {
  const val = animatedValues[kpi.label] ?? 0
  if (kpi.label === 'Revenue') return `$${val.toLocaleString()}`
  if (kpi.label === 'Rating') return (val / 10).toFixed(1)
  return val.toLocaleString()
}

onMounted(() => {
  fetchDashboard()
})
</script>

<template>
  <div class="space-y-8">
    <div>
      <h1 class="text-3xl font-bold text-gray-900 dark:text-white">Dashboard</h1>
      <p class="text-gray-500 mt-1">Welcome back! Here's what's happening with your store.</p>
    </div>

    <!-- KPI Cards -->
    <div v-if="isLoading" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      <div v-for="n in 4" :key="n" class="rounded-2xl border border-gray-200 dark:border-gray-800 p-6">
        <div class="flex items-center justify-between mb-4">
          <USkeleton class="w-10 h-10 rounded-xl" />
          <USkeleton class="h-4 w-16" />
        </div>
        <USkeleton class="h-8 w-24 mb-1" />
        <USkeleton class="h-4 w-16" />
      </div>
    </div>

    <div v-else class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      <div
        v-for="(kpi, i) in kpis"
        :key="kpi.label"
        class="rounded-2xl bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 p-6 transition-all duration-300 hover:shadow-lg hover:-translate-y-0.5 animate-fade-in-up"
        :style="{ animationDelay: `${i * 100}ms` }"
      >
        <div class="flex items-center justify-between mb-4">
          <div
            class="w-10 h-10 rounded-xl flex items-center justify-center text-white"
            :class="kpi.color"
          >
            <UIcon :name="kpi.icon" class="w-5 h-5" />
          </div>
          <UBadge
            v-if="kpi.change !== 0"
            :color="kpi.change > 0 ? 'success' : 'error'"
            variant="subtle"
            size="sm"
          >
            <UIcon
              :name="kpi.change > 0 ? 'i-heroicons-arrow-trending-up' : 'i-heroicons-arrow-trending-down'"
              class="w-3 h-3 mr-0.5"
            />
            {{ kpi.change > 0 ? '+' : '' }}{{ kpi.change }}%
          </UBadge>
        </div>
        <div class="text-3xl font-bold text-gray-900 dark:text-white tabular-nums">
          {{ formatAnimatedValue(kpi) }}
        </div>
        <div class="text-sm text-gray-500 mt-1">{{ kpi.label }}</div>
      </div>
    </div>

    <!-- Charts Row -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- Revenue Chart Placeholder -->
      <div class="rounded-2xl bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 p-6">
        <div class="flex items-center justify-between mb-6">
          <h2 class="text-lg font-semibold text-gray-900 dark:text-white">Revenue Overview</h2>
          <select class="text-sm border border-gray-300 dark:border-gray-700 rounded-lg px-3 py-1.5 bg-white dark:bg-gray-900 text-gray-900 dark:text-white">
            <option>Last 7 days</option>
            <option>Last 30 days</option>
            <option>Last 90 days</option>
          </select>
        </div>
        <!-- Chart placeholder - will use vue-echarts later -->
        <div class="h-64 rounded-xl bg-gradient-to-br from-primary/5 to-primary/10 flex items-center justify-center border-2 border-dashed border-primary/20">
          <div class="text-center">
            <UIcon name="i-heroicons-chart-bar" class="w-12 h-12 text-primary/40 mx-auto mb-2" />
            <p class="text-sm text-gray-500">ECharts revenue chart will render here</p>
            <p class="text-xs text-gray-400 mt-1">vue-echarts integration pending</p>
          </div>
        </div>
      </div>

      <!-- Orders by Status -->
      <div class="rounded-2xl bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 p-6">
        <div class="flex items-center justify-between mb-6">
          <h2 class="text-lg font-semibold text-gray-900 dark:text-white">Orders by Status</h2>
        </div>
        <div class="h-64 rounded-xl bg-gradient-to-br from-purple-500/5 to-purple-500/10 flex items-center justify-center border-2 border-dashed border-purple-500/20">
          <div class="text-center">
            <UIcon name="i-heroicons-chart-pie" class="w-12 h-12 text-purple-400/40 mx-auto mb-2" />
            <p class="text-sm text-gray-500">ECharts donut chart will render here</p>
            <p class="text-xs text-gray-400 mt-1">vue-echarts integration pending</p>
          </div>
        </div>
      </div>
    </div>

    <!-- Recent Orders Table -->
    <div class="rounded-2xl bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 overflow-hidden">
      <div class="p-6 border-b border-gray-200 dark:border-gray-800 flex items-center justify-between">
        <h2 class="text-lg font-semibold text-gray-900 dark:text-white">Recent Orders</h2>
        <UButton label="View All" variant="ghost" size="sm" to="/seller/orders" trailing-icon="i-heroicons-arrow-right" />
      </div>

      <div v-if="isLoading" class="p-6 space-y-4">
        <USkeleton v-for="n in 5" :key="n" class="h-14 w-full" />
      </div>

      <div v-else class="overflow-x-auto">
        <table class="w-full">
          <thead>
            <tr class="border-b border-gray-200 dark:border-gray-800">
              <th class="text-left text-xs font-semibold text-gray-500 uppercase tracking-wider px-6 py-3">Order</th>
              <th class="text-left text-xs font-semibold text-gray-500 uppercase tracking-wider px-6 py-3">Customer</th>
              <th class="text-left text-xs font-semibold text-gray-500 uppercase tracking-wider px-6 py-3">Product</th>
              <th class="text-left text-xs font-semibold text-gray-500 uppercase tracking-wider px-6 py-3">Total</th>
              <th class="text-left text-xs font-semibold text-gray-500 uppercase tracking-wider px-6 py-3">Status</th>
              <th class="text-left text-xs font-semibold text-gray-500 uppercase tracking-wider px-6 py-3">Date</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-gray-200 dark:divide-gray-800">
            <tr
              v-for="order in recentOrders"
              :key="order.id"
              class="hover:bg-gray-50 dark:hover:bg-gray-800/50 transition-colors"
            >
              <td class="px-6 py-4 text-sm font-medium text-primary">{{ order.orderNumber }}</td>
              <td class="px-6 py-4 text-sm text-gray-900 dark:text-white">{{ order.customer }}</td>
              <td class="px-6 py-4 text-sm text-gray-600 dark:text-gray-400">{{ order.product }}</td>
              <td class="px-6 py-4 text-sm font-semibold text-gray-900 dark:text-white">{{ formatPrice(order.total) }}</td>
              <td class="px-6 py-4">
                <UBadge
                  :color="(statusConfig[order.status]?.color as any) || 'gray'"
                  variant="subtle"
                  size="sm"
                >
                  {{ order.status.charAt(0).toUpperCase() + order.status.slice(1) }}
                </UBadge>
              </td>
              <td class="px-6 py-4 text-sm text-gray-500">{{ formatDate(order.date) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<style scoped>
@keyframes fade-in-up {
  from {
    opacity: 0;
    transform: translateY(16px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
.animate-fade-in-up {
  animation: fade-in-up 0.5s ease-out both;
}
</style>
