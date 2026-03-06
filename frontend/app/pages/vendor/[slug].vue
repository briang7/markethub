<script setup lang="ts">
import { VENDOR_QUERY, PRODUCTS_QUERY } from '~/graphql/queries'

const route = useRoute()
const config = useRuntimeConfig()

const isLoading = ref(true)
const vendor = ref<any>(null)
const products = ref<any[]>([])
const sortBy = ref('newest')

const sortOptions = [
  { value: 'newest', label: 'Newest First' },
  { value: 'price-asc', label: 'Price: Low to High' },
  { value: 'price-desc', label: 'Price: High to Low' },
  { value: 'popular', label: 'Most Popular' },
]

const sortMap: Record<string, { sortBy: string; sortOrder: string }> = {
  newest: { sortBy: 'created_at', sortOrder: 'desc' },
  'price-asc': { sortBy: 'price', sortOrder: 'asc' },
  'price-desc': { sortBy: 'price', sortOrder: 'desc' },
  popular: { sortBy: 'rating', sortOrder: 'desc' },
}

async function fetchVendor() {
  isLoading.value = true
  try {
    const slug = route.params.slug as string

    const vendorRes = await $fetch<any>(config.public.graphqlUrl as string, {
      method: 'POST',
      body: { query: VENDOR_QUERY, variables: { slug } },
    })

    if (vendorRes.data?.vendor) {
      const v = vendorRes.data.vendor
      vendor.value = {
        id: v.id,
        slug: v.slug,
        name: v.storeName,
        description: v.description,
        bannerUrl: v.banner || `https://picsum.photos/seed/banner-${v.slug}/1600/400`,
        logoUrl: v.logo || `https://picsum.photos/seed/logo-${v.slug}/200/200`,
        rating: v.rating,
        totalSales: v.totalSales,
        totalRevenue: v.totalRevenue,
        memberSince: v.createdAt,
      }

      await fetchProducts(v.id)
    }
  } catch {
    // Handle error
  } finally {
    isLoading.value = false
  }
}

async function fetchProducts(vendorId?: string) {
  const vid = vendorId || vendor.value?.id
  if (!vid) return

  const sort = sortMap[sortBy.value] || sortMap.newest
  const productsRes = await $fetch<any>(config.public.graphqlUrl as string, {
    method: 'POST',
    body: {
      query: PRODUCTS_QUERY,
      variables: { vendorId: vid, first: 20, sortBy: sort.sortBy, sortOrder: sort.sortOrder },
    },
  })

  if (productsRes.data?.products?.edges) {
    products.value = productsRes.data.products.edges.map((e: any) => {
      const p = e.node
      return {
        id: p.id,
        slug: p.slug,
        name: p.name,
        price: p.price,
        compareAtPrice: p.compareAtPrice,
        rating: p.rating,
        reviewCount: p.reviewCount,
        imageUrl: p.images?.[0] || `https://picsum.photos/seed/${p.slug}/400/400`,
        vendor: { name: p.vendorName, slug: vendor.value?.slug || '' },
      }
    })
  }
}

watch(sortBy, () => fetchProducts())

function formatDate(d: string) {
  return new Date(d).toLocaleDateString('en-US', { year: 'numeric', month: 'long' })
}

onMounted(() => {
  fetchVendor()
})
</script>

<template>
  <div>
    <!-- Loading skeleton -->
    <div v-if="isLoading">
      <USkeleton class="h-64 w-full" />
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
        <div class="flex items-end gap-6 -mt-16">
          <USkeleton class="w-28 h-28 rounded-2xl" />
          <div class="space-y-2 flex-1">
            <USkeleton class="h-8 w-48" />
            <USkeleton class="h-4 w-96" />
          </div>
        </div>
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          <div v-for="n in 8" :key="n" class="rounded-2xl border border-gray-200 dark:border-gray-800 overflow-hidden">
            <USkeleton class="aspect-square w-full" />
            <div class="p-4 space-y-3">
              <USkeleton class="h-3 w-1/3" />
              <USkeleton class="h-4 w-3/4" />
              <USkeleton class="h-5 w-1/4" />
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Vendor detail -->
    <div v-else-if="vendor">
      <!-- Banner -->
      <div class="relative h-64 md:h-80 overflow-hidden">
        <img :src="vendor.bannerUrl" :alt="vendor.name" class="w-full h-full object-cover">
        <div class="absolute inset-0 bg-gradient-to-t from-black/60 via-black/20 to-transparent" />
      </div>

      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <!-- Store header -->
        <div class="flex flex-col md:flex-row items-start md:items-end gap-6 -mt-16 relative z-10 pb-8 border-b border-gray-200 dark:border-gray-800">
          <img :src="vendor.logoUrl" :alt="vendor.name" class="w-28 h-28 rounded-2xl border-4 border-white dark:border-gray-950 object-cover shadow-lg">
          <div class="flex-1">
            <h1 class="text-3xl font-bold text-gray-900 dark:text-white mb-1">{{ vendor.name }}</h1>
            <div class="flex flex-wrap items-center gap-4 text-sm text-gray-500">
              <span class="flex items-center gap-1">
                <UIcon name="i-heroicons-star-solid" class="w-4 h-4 text-amber-400" />
                {{ vendor.rating.toFixed(1) }}
              </span>
              <span class="flex items-center gap-1">
                <UIcon name="i-heroicons-shopping-bag" class="w-4 h-4" />
                {{ vendor.totalSales.toLocaleString() }} sales
              </span>
              <span class="flex items-center gap-1">
                <UIcon name="i-heroicons-calendar" class="w-4 h-4" />
                Member since {{ formatDate(vendor.memberSince) }}
              </span>
            </div>
          </div>
          <UButton icon="i-heroicons-chat-bubble-left-right" label="Contact Seller" variant="outline" />
        </div>

        <!-- Store info -->
        <div class="grid grid-cols-2 md:grid-cols-4 gap-4 py-8">
          <div class="text-center p-4 rounded-xl bg-gray-50 dark:bg-gray-900">
            <div class="text-2xl font-bold text-gray-900 dark:text-white">{{ products.length }}</div>
            <div class="text-sm text-gray-500">Products</div>
          </div>
          <div class="text-center p-4 rounded-xl bg-gray-50 dark:bg-gray-900">
            <div class="text-2xl font-bold text-gray-900 dark:text-white">{{ vendor.totalSales.toLocaleString() }}</div>
            <div class="text-sm text-gray-500">Total Sales</div>
          </div>
          <div class="text-center p-4 rounded-xl bg-gray-50 dark:bg-gray-900">
            <div class="text-2xl font-bold text-gray-900 dark:text-white flex items-center justify-center gap-1">
              <UIcon name="i-heroicons-star-solid" class="w-5 h-5 text-amber-400" />
              {{ vendor.rating.toFixed(1) }}
            </div>
            <div class="text-sm text-gray-500">Average Rating</div>
          </div>
          <div class="text-center p-4 rounded-xl bg-gray-50 dark:bg-gray-900">
            <div class="text-2xl font-bold text-gray-900 dark:text-white">${{ Math.round(vendor.totalRevenue).toLocaleString() }}</div>
            <div class="text-sm text-gray-500">Total Revenue</div>
          </div>
        </div>

        <!-- About -->
        <div v-if="vendor.description" class="py-6 border-t border-gray-200 dark:border-gray-800">
          <h2 class="text-lg font-semibold text-gray-900 dark:text-white mb-3">About {{ vendor.name }}</h2>
          <p class="text-gray-600 dark:text-gray-400 max-w-3xl">{{ vendor.description }}</p>
        </div>

        <!-- Products header -->
        <div class="flex items-center justify-between py-6 border-t border-gray-200 dark:border-gray-800">
          <h2 class="text-2xl font-bold text-gray-900 dark:text-white">
            Products ({{ products.length }})
          </h2>
          <div class="flex items-center gap-2">
            <span class="text-sm text-gray-500">Sort:</span>
            <select
              v-model="sortBy"
              class="text-sm border border-gray-300 dark:border-gray-700 rounded-lg px-3 py-2 bg-white dark:bg-gray-900 text-gray-900 dark:text-white"
            >
              <option v-for="opt in sortOptions" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
            </select>
          </div>
        </div>

        <!-- Products grid -->
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 pb-12">
          <div
            v-for="(product, i) in products"
            :key="product.id"
            class="animate-fade-in-up"
            :style="{ animationDelay: `${i * 80}ms` }"
          >
            <ProductCard :product="product" />
          </div>
        </div>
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
