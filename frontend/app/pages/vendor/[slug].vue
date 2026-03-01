<script setup lang="ts">
// TODO: Wire up with actual GraphQL query via villus
// import { useQuery } from 'villus'
// import { VENDOR_DETAIL_QUERY } from '~/graphql/queries/vendors'

const route = useRoute()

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

async function fetchVendor() {
  isLoading.value = true
  // TODO: Replace with actual GraphQL query
  await new Promise(resolve => setTimeout(resolve, 700))

  vendor.value = {
    id: 'v1',
    slug: route.params.slug,
    name: 'AudioTech',
    tagline: 'Premium audio equipment for discerning listeners',
    description: 'Founded in 2020, AudioTech specializes in premium audio equipment designed for audiophiles and music professionals. Each product is meticulously engineered for exceptional sound quality and durability.',
    bannerUrl: 'https://picsum.photos/seed/banner1/1600/400',
    logoUrl: 'https://picsum.photos/seed/vendor1/200/200',
    rating: 4.7,
    totalReviews: 892,
    totalSales: 5430,
    totalProducts: 24,
    memberSince: '2020-03-15',
    location: 'San Francisco, CA',
    responseTime: 'Usually within 2 hours',
  }

  products.value = Array.from({ length: 8 }, (_, i) => ({
    id: `vp-${i}`,
    slug: `vendor-product-${i}`,
    name: [
      'Wireless Headphones Pro', 'Studio Monitors', 'Bluetooth Speaker', 'USB DAC',
      'In-Ear Monitors', 'Portable Amplifier', 'Microphone Bundle', 'Audio Interface',
    ][i],
    price: [199.99, 349.99, 79.99, 59.99, 149.99, 89.99, 129.99, 219.99][i],
    compareAtPrice: i % 3 === 0 ? [249.99, 399.99, 99.99, 79.99, 179.99, 109.99, 159.99, 269.99][i] : null,
    rating: [4.5, 4.8, 4.6, 4.1, 4.7, 4.3, 4.9, 4.4][i],
    reviewCount: [128, 45, 89, 23, 67, 34, 156, 78][i],
    imageUrl: `https://picsum.photos/seed/vp${i}/400/400`,
    vendor: { name: 'AudioTech', slug: route.params.slug as string },
  }))

  isLoading.value = false
}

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
        <img
          :src="vendor.bannerUrl"
          :alt="vendor.name"
          class="w-full h-full object-cover"
        >
        <div class="absolute inset-0 bg-gradient-to-t from-black/60 via-black/20 to-transparent" />
      </div>

      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <!-- Store header -->
        <div class="flex flex-col md:flex-row items-start md:items-end gap-6 -mt-16 relative z-10 pb-8 border-b border-gray-200 dark:border-gray-800">
          <img
            :src="vendor.logoUrl"
            :alt="vendor.name"
            class="w-28 h-28 rounded-2xl border-4 border-white dark:border-gray-950 object-cover shadow-lg"
          >
          <div class="flex-1">
            <h1 class="text-3xl font-bold text-gray-900 dark:text-white mb-1">{{ vendor.name }}</h1>
            <p class="text-gray-600 dark:text-gray-400 mb-3">{{ vendor.tagline }}</p>
            <div class="flex flex-wrap items-center gap-4 text-sm text-gray-500">
              <span class="flex items-center gap-1">
                <UIcon name="i-heroicons-star-solid" class="w-4 h-4 text-amber-400" />
                {{ vendor.rating }} ({{ vendor.totalReviews }} reviews)
              </span>
              <span class="flex items-center gap-1">
                <UIcon name="i-heroicons-shopping-bag" class="w-4 h-4" />
                {{ vendor.totalSales.toLocaleString() }} sales
              </span>
              <span class="flex items-center gap-1">
                <UIcon name="i-heroicons-map-pin" class="w-4 h-4" />
                {{ vendor.location }}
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
            <div class="text-2xl font-bold text-gray-900 dark:text-white">{{ vendor.totalProducts }}</div>
            <div class="text-sm text-gray-500">Products</div>
          </div>
          <div class="text-center p-4 rounded-xl bg-gray-50 dark:bg-gray-900">
            <div class="text-2xl font-bold text-gray-900 dark:text-white">{{ vendor.totalSales.toLocaleString() }}</div>
            <div class="text-sm text-gray-500">Total Sales</div>
          </div>
          <div class="text-center p-4 rounded-xl bg-gray-50 dark:bg-gray-900">
            <div class="text-2xl font-bold text-gray-900 dark:text-white flex items-center justify-center gap-1">
              <UIcon name="i-heroicons-star-solid" class="w-5 h-5 text-amber-400" />
              {{ vendor.rating }}
            </div>
            <div class="text-sm text-gray-500">Average Rating</div>
          </div>
          <div class="text-center p-4 rounded-xl bg-gray-50 dark:bg-gray-900">
            <div class="text-2xl font-bold text-gray-900 dark:text-white">{{ vendor.responseTime }}</div>
            <div class="text-sm text-gray-500">Response Time</div>
          </div>
        </div>

        <!-- About -->
        <div class="py-6 border-t border-gray-200 dark:border-gray-800">
          <h2 class="text-lg font-semibold text-gray-900 dark:text-white mb-3">About {{ vendor.name }}</h2>
          <p class="text-gray-600 dark:text-gray-400 max-w-3xl">{{ vendor.description }}</p>
        </div>

        <!-- Products header -->
        <div class="flex items-center justify-between py-6 border-t border-gray-200 dark:border-gray-800">
          <h2 class="text-2xl font-bold text-gray-900 dark:text-white">
            Products ({{ vendor.totalProducts }})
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
