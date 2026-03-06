<script setup lang="ts">
import { VENDOR_ANALYTICS_QUERY, SELLER_ORDERS_QUERY, VENDORS_QUERY } from '~/graphql/queries'
import { useAuthStore } from '~/stores/auth'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { LineChart, PieChart, BarChart } from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent,
} from 'echarts/components'
import VChart from 'vue-echarts'

use([CanvasRenderer, LineChart, PieChart, BarChart, TitleComponent, TooltipComponent, LegendComponent, GridComponent])

definePageMeta({
  layout: 'seller',
})

const config = useRuntimeConfig()
const authStore = useAuthStore()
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
const analytics = ref<any>(null)
const animatedValues = reactive<Record<string, number>>({})

function animateCounter(key: string, target: number, duration: number = 1500) {
  const startTime = performance.now()
  function update(currentTime: number) {
    const elapsed = currentTime - startTime
    const progress = Math.min(elapsed / duration, 1)
    const eased = 1 - Math.pow(1 - progress, 3)
    animatedValues[key] = Math.floor(target * eased)
    if (progress < 1) requestAnimationFrame(update)
    else animatedValues[key] = target
  }
  requestAnimationFrame(update)
}

async function fetchDashboard() {
  isLoading.value = true
  try {
    const headers: Record<string, string> = { 'Content-Type': 'application/json' }
    if (authStore.accessToken) headers.Authorization = `Bearer ${authStore.accessToken}`

    // First get the vendor ID for this seller
    const vendorsRes = await $fetch<any>(config.public.graphqlUrl as string, {
      method: 'POST',
      headers,
      body: { query: VENDORS_QUERY },
    })

    const myVendor = vendorsRes.data?.vendors?.find((v: any) => v.userId === authStore.user?.id)
    if (!myVendor) {
      isLoading.value = false
      return
    }

    const [analyticsRes, ordersRes] = await Promise.all([
      $fetch<any>(config.public.graphqlUrl as string, {
        method: 'POST',
        headers,
        body: { query: VENDOR_ANALYTICS_QUERY, variables: { vendorId: myVendor.id } },
      }),
      $fetch<any>(config.public.graphqlUrl as string, {
        method: 'POST',
        headers,
        body: { query: SELLER_ORDERS_QUERY, variables: { vendorId: myVendor.id } },
      }),
    ])

    if (analyticsRes.data?.vendorAnalytics) {
      analytics.value = analyticsRes.data.vendorAnalytics
      const a = analytics.value

      kpis.value = [
        { label: 'Revenue', value: Math.round(a.totalRevenue), displayValue: `$${Math.round(a.totalRevenue).toLocaleString()}`, change: 0, icon: 'i-heroicons-banknotes', color: 'bg-green-500' },
        { label: 'Orders', value: a.totalOrders, displayValue: String(a.totalOrders), change: 0, icon: 'i-heroicons-shopping-bag', color: 'bg-blue-500' },
        { label: 'Products', value: a.totalProducts, displayValue: String(a.totalProducts), change: 0, icon: 'i-heroicons-cube', color: 'bg-purple-500' },
        { label: 'Rating', value: Math.round(a.averageRating * 10), displayValue: a.averageRating.toFixed(1), change: 0, icon: 'i-heroicons-star', color: 'bg-amber-500' },
      ]
    }

    if (ordersRes.data?.sellerOrders) {
      recentOrders.value = ordersRes.data.sellerOrders.slice(0, 5).map((o: any) => ({
        id: o.id,
        orderNumber: o.orderNumber,
        customer: o.shippingAddress ? `${o.shippingAddress.firstName} ${o.shippingAddress.lastName?.charAt(0)}.` : 'Customer',
        product: o.items?.[0]?.productName || 'Product',
        total: o.total,
        status: o.status,
        date: o.createdAt,
      }))
    }
  } catch {
    // Handle error
  } finally {
    isLoading.value = false
    nextTick(() => {
      kpis.value.forEach((kpi, i) => {
        setTimeout(() => animateCounter(kpi.label, kpi.value), i * 150)
      })
    })
  }
}

// ECharts options
const revenueChartOption = computed(() => {
  if (!analytics.value?.revenueChart) return {}
  const data = analytics.value.revenueChart
  return {
    tooltip: { trigger: 'axis', formatter: (params: any) => {
      const p = params[0]
      return `${p.name}<br/>Revenue: $${p.value.toLocaleString()}`
    }},
    grid: { left: 50, right: 20, top: 20, bottom: 30 },
    xAxis: { type: 'category', data: data.map((d: any) => d.date.slice(5)), axisLabel: { fontSize: 10 }, boundaryGap: false },
    yAxis: { type: 'value', axisLabel: { formatter: (v: number) => `$${v}` } },
    series: [{
      type: 'line',
      data: data.map((d: any) => d.revenue),
      smooth: true,
      areaStyle: { opacity: 0.15 },
      lineStyle: { width: 2 },
      itemStyle: { color: '#3b82f6' },
    }],
  }
})

const orderStatusChartOption = computed(() => {
  if (!analytics.value?.orderStatusBreakdown) return {}
  const data = analytics.value.orderStatusBreakdown
  const colors: Record<string, string> = { pending: '#f59e0b', paid: '#3b82f6', processing: '#8b5cf6', shipped: '#06b6d4', delivered: '#10b981', cancelled: '#ef4444', refunded: '#6b7280' }
  return {
    tooltip: { trigger: 'item' },
    legend: { bottom: 0, textStyle: { fontSize: 11 } },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      avoidLabelOverlap: false,
      itemStyle: { borderRadius: 6, borderColor: '#fff', borderWidth: 2 },
      label: { show: false },
      emphasis: { label: { show: true, fontSize: 14, fontWeight: 'bold' } },
      data: data.map((d: any) => ({
        name: d.status.charAt(0).toUpperCase() + d.status.slice(1),
        value: d.count,
        itemStyle: { color: colors[d.status] || '#6b7280' },
      })),
    }],
  }
})

const topProductsChartOption = computed(() => {
  if (!analytics.value?.topProducts?.length) return null
  const data = analytics.value.topProducts.slice(0, 5)
  return {
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: 120, right: 30, top: 10, bottom: 30 },
    xAxis: { type: 'value', axisLabel: { formatter: (v: number) => `$${v}` } },
    yAxis: { type: 'category', data: data.map((d: any) => d.name).reverse(), axisLabel: { fontSize: 11 } },
    series: [{
      type: 'bar',
      data: data.map((d: any) => d.revenue).reverse(),
      itemStyle: { color: '#8b5cf6', borderRadius: [0, 4, 4, 0] },
      barWidth: '60%',
    }],
  }
})

const statusConfig: Record<string, { color: string; icon: string }> = {
  pending: { color: 'warning', icon: 'i-heroicons-clock' },
  paid: { color: 'info', icon: 'i-heroicons-check' },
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
          <div class="w-10 h-10 rounded-xl flex items-center justify-center text-white" :class="kpi.color">
            <UIcon :name="kpi.icon" class="w-5 h-5" />
          </div>
        </div>
        <div class="text-3xl font-bold text-gray-900 dark:text-white tabular-nums">
          {{ formatAnimatedValue(kpi) }}
        </div>
        <div class="text-sm text-gray-500 mt-1">{{ kpi.label }}</div>
      </div>
    </div>

    <!-- Charts Row -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- Revenue Chart -->
      <div class="rounded-2xl bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 p-6">
        <h2 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">Revenue Overview (30 Days)</h2>
        <div v-if="analytics?.revenueChart" class="h-64">
          <v-chart :option="revenueChartOption" autoresize />
        </div>
        <div v-else class="h-64 flex items-center justify-center text-gray-400">
          <p class="text-sm">No revenue data available</p>
        </div>
      </div>

      <!-- Orders by Status -->
      <div class="rounded-2xl bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 p-6">
        <h2 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">Orders by Status</h2>
        <div v-if="analytics?.orderStatusBreakdown?.length" class="h-64">
          <v-chart :option="orderStatusChartOption" autoresize />
        </div>
        <div v-else class="h-64 flex items-center justify-center text-gray-400">
          <p class="text-sm">No order data available</p>
        </div>
      </div>
    </div>

    <!-- Top Products Chart -->
    <div v-if="topProductsChartOption" class="rounded-2xl bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 p-6">
      <h2 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">Top Products by Revenue</h2>
      <div class="h-64">
        <v-chart :option="topProductsChartOption" autoresize />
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

      <div v-else-if="recentOrders.length === 0" class="p-12 text-center text-gray-500">
        <UIcon name="i-heroicons-inbox" class="w-10 h-10 mx-auto mb-2 text-gray-400" />
        <p class="text-sm">No orders yet</p>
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
