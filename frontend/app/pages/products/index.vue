<script setup lang="ts">
// TODO: Wire up with actual GraphQL query via villus
// import { useQuery } from 'villus'
// import { PRODUCTS_QUERY } from '~/graphql/queries/products'

const route = useRoute()
const router = useRouter()

const isLoading = ref(true)
const products = ref<any[]>([])
const totalProducts = ref(0)
const currentPage = ref(1)
const perPage = 12

// Filters
const selectedCategory = ref(route.query.category as string || '')
const searchQuery = ref(route.query.q as string || '')
const priceRange = ref<[number, number]>([0, 1000])
const minRating = ref(0)
const sortBy = ref('newest')
const showFilters = ref(true)

const categories = [
  { value: '', label: 'All Categories' },
  { value: 'electronics', label: 'Electronics' },
  { value: 'fashion', label: 'Fashion' },
  { value: 'home-garden', label: 'Home & Garden' },
  { value: 'sports', label: 'Sports' },
  { value: 'books', label: 'Books' },
  { value: 'art', label: 'Art' },
  { value: 'food', label: 'Food' },
  { value: 'handmade', label: 'Handmade' },
]

const sortOptions = [
  { value: 'newest', label: 'Newest First' },
  { value: 'price-asc', label: 'Price: Low to High' },
  { value: 'price-desc', label: 'Price: High to Low' },
  { value: 'rating', label: 'Highest Rated' },
  { value: 'popular', label: 'Most Popular' },
]

const totalPages = computed(() => Math.ceil(totalProducts.value / perPage))

// Mock data fetch
async function fetchProducts() {
  isLoading.value = true
  // TODO: Replace with actual GraphQL query
  // const { data } = await useQuery({
  //   query: PRODUCTS_QUERY,
  //   variables: {
  //     category: selectedCategory.value,
  //     search: searchQuery.value,
  //     minPrice: priceRange.value[0],
  //     maxPrice: priceRange.value[1],
  //     minRating: minRating.value,
  //     sort: sortBy.value,
  //     page: currentPage.value,
  //     perPage,
  //   },
  // })
  await new Promise(resolve => setTimeout(resolve, 800))

  // Placeholder products
  const mockProducts = Array.from({ length: perPage }, (_, i) => ({
    id: `${(currentPage.value - 1) * perPage + i + 1}`,
    slug: `product-${(currentPage.value - 1) * perPage + i + 1}`,
    name: `Product ${(currentPage.value - 1) * perPage + i + 1}`,
    price: Math.round(Math.random() * 200 * 100) / 100 + 9.99,
    compareAtPrice: Math.random() > 0.6 ? Math.round(Math.random() * 100 + 200 * 100) / 100 + 50 : null,
    rating: Math.round((3.5 + Math.random() * 1.5) * 10) / 10,
    reviewCount: Math.floor(Math.random() * 200),
    imageUrl: `https://picsum.photos/seed/p${(currentPage.value - 1) * perPage + i + 1}/400/400`,
    vendor: {
      name: ['AudioTech', 'EcoWear', 'SmartLiving', 'CraftHouse', 'PixelPerfect'][i % 5],
      slug: ['audiotech', 'ecowear', 'smartliving', 'crafthouse', 'pixelperfect'][i % 5],
    },
  }))

  products.value = mockProducts
  totalProducts.value = 96
  isLoading.value = false
}

function changePage(page: number) {
  currentPage.value = page
  window.scrollTo({ top: 0, behavior: 'smooth' })
  fetchProducts()
}

function applyFilters() {
  currentPage.value = 1
  router.push({
    query: {
      ...(selectedCategory.value && { category: selectedCategory.value }),
      ...(searchQuery.value && { q: searchQuery.value }),
    },
  })
  fetchProducts()
}

function clearFilters() {
  selectedCategory.value = ''
  searchQuery.value = ''
  priceRange.value = [0, 1000]
  minRating.value = 0
  sortBy.value = 'newest'
  currentPage.value = 1
  router.push({ query: {} })
  fetchProducts()
}

onMounted(() => {
  fetchProducts()
})
</script>

<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
    <!-- Page header -->
    <div class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 mb-8">
      <div>
        <h1 class="text-3xl font-bold text-gray-900 dark:text-white">Products</h1>
        <p class="text-gray-500 mt-1">
          <template v-if="!isLoading">{{ totalProducts }} products found</template>
          <template v-else>Loading products...</template>
        </p>
      </div>
      <div class="flex items-center gap-3">
        <UButton
          icon="i-heroicons-funnel"
          :label="showFilters ? 'Hide Filters' : 'Show Filters'"
          variant="outline"
          class="lg:hidden"
          @click="showFilters = !showFilters"
        />
        <div class="flex items-center gap-2">
          <span class="text-sm text-gray-500 whitespace-nowrap">Sort by:</span>
          <select
            v-model="sortBy"
            class="text-sm border border-gray-300 dark:border-gray-700 rounded-lg px-3 py-2 bg-white dark:bg-gray-900 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary focus:border-primary"
            @change="applyFilters"
          >
            <option v-for="opt in sortOptions" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
          </select>
        </div>
      </div>
    </div>

    <div class="flex gap-8">
      <!-- Sidebar Filters -->
      <Transition
        enter-active-class="transition-all duration-300 ease-out"
        enter-from-class="opacity-0 -translate-x-4"
        enter-to-class="opacity-100 translate-x-0"
        leave-active-class="transition-all duration-200 ease-in"
        leave-from-class="opacity-100 translate-x-0"
        leave-to-class="opacity-0 -translate-x-4"
      >
        <aside
          v-show="showFilters"
          class="w-64 flex-shrink-0 hidden lg:block"
        >
          <div class="sticky top-24 space-y-6">
            <!-- Search -->
            <div>
              <label class="text-sm font-semibold text-gray-900 dark:text-white mb-2 block">Search</label>
              <UInput
                v-model="searchQuery"
                placeholder="Search products..."
                icon="i-heroicons-magnifying-glass"
                @keydown.enter="applyFilters"
              />
            </div>

            <!-- Categories -->
            <div>
              <label class="text-sm font-semibold text-gray-900 dark:text-white mb-3 block">Category</label>
              <div class="space-y-1">
                <button
                  v-for="cat in categories"
                  :key="cat.value"
                  class="w-full text-left px-3 py-2 rounded-lg text-sm transition-colors"
                  :class="selectedCategory === cat.value
                    ? 'bg-primary/10 text-primary font-medium'
                    : 'text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800'"
                  @click="selectedCategory = cat.value; applyFilters()"
                >
                  {{ cat.label }}
                </button>
              </div>
            </div>

            <!-- Price Range -->
            <div>
              <label class="text-sm font-semibold text-gray-900 dark:text-white mb-3 block">Price Range</label>
              <div class="flex items-center gap-2">
                <UInput
                  v-model.number="priceRange[0]"
                  type="number"
                  placeholder="Min"
                  size="sm"
                />
                <span class="text-gray-400">-</span>
                <UInput
                  v-model.number="priceRange[1]"
                  type="number"
                  placeholder="Max"
                  size="sm"
                />
              </div>
            </div>

            <!-- Rating Filter -->
            <div>
              <label class="text-sm font-semibold text-gray-900 dark:text-white mb-3 block">Minimum Rating</label>
              <div class="space-y-1">
                <button
                  v-for="r in [4, 3, 2, 1, 0]"
                  :key="r"
                  class="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-sm transition-colors"
                  :class="minRating === r
                    ? 'bg-primary/10 text-primary'
                    : 'text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800'"
                  @click="minRating = r; applyFilters()"
                >
                  <div class="flex items-center">
                    <UIcon
                      v-for="s in 5"
                      :key="s"
                      :name="s <= r ? 'i-heroicons-star-solid' : 'i-heroicons-star'"
                      class="w-3.5 h-3.5"
                      :class="s <= r ? 'text-amber-400' : 'text-gray-300 dark:text-gray-600'"
                    />
                  </div>
                  <span>{{ r === 0 ? 'Any' : `${r}+ stars` }}</span>
                </button>
              </div>
            </div>

            <!-- Apply/Clear -->
            <div class="flex gap-2 pt-2">
              <UButton label="Apply" variant="solid" block @click="applyFilters" />
              <UButton label="Clear" variant="outline" block @click="clearFilters" />
            </div>
          </div>
        </aside>
      </Transition>

      <!-- Products Grid -->
      <div class="flex-1">
        <!-- Skeleton loading -->
        <div v-if="isLoading" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          <div
            v-for="n in perPage"
            :key="n"
            class="rounded-2xl border border-gray-200 dark:border-gray-800 overflow-hidden"
          >
            <USkeleton class="aspect-square w-full" />
            <div class="p-4 space-y-3">
              <USkeleton class="h-3 w-1/3" />
              <USkeleton class="h-4 w-3/4" />
              <USkeleton class="h-3 w-1/2" />
              <USkeleton class="h-5 w-1/4" />
            </div>
          </div>
        </div>

        <!-- Products -->
        <div v-else-if="products.length > 0">
          <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            <div
              v-for="(product, i) in products"
              :key="product.id"
              class="animate-fade-in-up"
              :style="{ animationDelay: `${i * 50}ms` }"
            >
              <ProductCard :product="product" />
            </div>
          </div>

          <!-- Pagination -->
          <div v-if="totalPages > 1" class="mt-12 flex items-center justify-center gap-2">
            <UButton
              icon="i-heroicons-chevron-left"
              variant="outline"
              size="sm"
              :disabled="currentPage <= 1"
              @click="changePage(currentPage - 1)"
            />
            <template v-for="page in totalPages" :key="page">
              <UButton
                v-if="page === 1 || page === totalPages || (page >= currentPage - 1 && page <= currentPage + 1)"
                :label="String(page)"
                :variant="page === currentPage ? 'solid' : 'outline'"
                size="sm"
                @click="changePage(page)"
              />
              <span
                v-else-if="page === currentPage - 2 || page === currentPage + 2"
                class="text-gray-400 px-1"
              >...</span>
            </template>
            <UButton
              icon="i-heroicons-chevron-right"
              variant="outline"
              size="sm"
              :disabled="currentPage >= totalPages"
              @click="changePage(currentPage + 1)"
            />
          </div>
        </div>

        <!-- Empty state -->
        <div v-else class="text-center py-20">
          <div class="w-20 h-20 rounded-full bg-gray-100 dark:bg-gray-800 flex items-center justify-center mx-auto mb-4">
            <UIcon name="i-heroicons-magnifying-glass" class="w-10 h-10 text-gray-400" />
          </div>
          <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">No products found</h3>
          <p class="text-gray-500 mb-6">Try adjusting your filters or search term.</p>
          <UButton label="Clear All Filters" variant="outline" @click="clearFilters" />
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
