<script setup lang="ts">
import { PRODUCTS_QUERY, CATEGORIES_QUERY } from '~/graphql/queries'

const route = useRoute()
const router = useRouter()
const config = useRuntimeConfig()

const isLoading = ref(true)
const products = ref<any[]>([])
const totalProducts = ref(0)
const endCursor = ref<string | null>(null)
const hasNextPage = ref(false)
const currentPage = ref(1)
const perPage = 12

// Pagination cursor history: cursors[0]=null (page 1), cursors[1]=endCursor after page 1, etc.
const cursorHistory = ref<(string | null)[]>([null])

// Filters
const selectedCategory = ref(route.query.category as string || '')
const searchQuery = ref(route.query.q as string || '')
const minPrice = ref<number | null>(null)
const maxPrice = ref<number | null>(null)
const minRating = ref(0)
const sortBy = ref('created_at')
const sortOrder = ref('desc')
const showFilters = ref(true)

// Hierarchical categories
interface CategoryItem {
  value: string
  label: string
  children?: CategoryItem[]
}
const categories = ref<CategoryItem[]>([])

async function fetchCategories() {
  try {
    const res = await $fetch<any>(config.public.graphqlUrl as string, {
      method: 'POST',
      body: { query: CATEGORIES_QUERY },
    })
    if (res.data?.categories) {
      const allCats = res.data.categories
      const topLevel = allCats.filter((c: any) => !c.parentId)
      categories.value = topLevel.map((parent: any) => ({
        value: parent.id,
        label: parent.name,
        children: allCats
          .filter((c: any) => c.parentId === parent.id)
          .map((c: any) => ({ value: c.id, label: c.name })),
      }))
    }
  } catch {
    // Keep defaults
  }
}

const sortOptions = [
  { value: 'created_at:desc', label: 'Newest First' },
  { value: 'price:asc', label: 'Price: Low to High' },
  { value: 'price:desc', label: 'Price: High to Low' },
  { value: 'rating:desc', label: 'Highest Rated' },
  { value: 'name:asc', label: 'Name A-Z' },
]
const selectedSort = ref('created_at:desc')

const totalPages = computed(() => Math.ceil(totalProducts.value / perPage))

function mapProduct(node: any) {
  return {
    id: node.id,
    slug: node.slug,
    name: node.name,
    price: node.price,
    compareAtPrice: node.compareAtPrice,
    rating: node.rating,
    reviewCount: node.reviewCount,
    imageUrl: node.images?.[0] || 'https://picsum.photos/seed/fallback/400/400',
    vendor: {
      name: node.vendorName || '',
      slug: (node.vendorName || '').toLowerCase().replace(/\s+/g, '-'),
    },
  }
}

async function fetchProducts() {
  isLoading.value = true

  const [field, order] = selectedSort.value.split(':')
  sortBy.value = field
  sortOrder.value = order

  try {
    const variables: any = {
      first: perPage,
      sortBy: sortBy.value,
      sortOrder: sortOrder.value,
    }
    // Use cursor for pagination (null for page 1)
    const cursor = cursorHistory.value[currentPage.value - 1]
    if (cursor) variables.after = cursor

    if (selectedCategory.value) variables.categoryId = selectedCategory.value
    if (searchQuery.value) variables.search = searchQuery.value
    if (minPrice.value != null) variables.minPrice = minPrice.value
    if (maxPrice.value != null) variables.maxPrice = maxPrice.value
    if (minRating.value > 0) variables.minRating = minRating.value

    const res = await $fetch<any>(config.public.graphqlUrl as string, {
      method: 'POST',
      body: { query: PRODUCTS_QUERY, variables },
    })

    const conn = res.data?.products
    if (conn) {
      products.value = conn.edges.map((e: any) => mapProduct(e.node))
      totalProducts.value = conn.totalCount
      hasNextPage.value = conn.pageInfo.hasNextPage
      endCursor.value = conn.pageInfo.endCursor

      // Store cursor for next page
      if (conn.pageInfo.endCursor && currentPage.value >= cursorHistory.value.length) {
        cursorHistory.value.push(conn.pageInfo.endCursor)
      }
    }
  } catch (err) {
    console.error('Failed to fetch products:', err)
    products.value = []
    totalProducts.value = 0
  }

  isLoading.value = false
}

function goToPage(page: number) {
  if (page < 1 || page > totalPages.value || page === currentPage.value) return
  currentPage.value = page
  fetchProducts()
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

function onSortChange() {
  currentPage.value = 1
  cursorHistory.value = [null]
  fetchProducts()
}

function applyFilters() {
  currentPage.value = 1
  cursorHistory.value = [null]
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
  minPrice.value = null
  maxPrice.value = null
  minRating.value = 0
  selectedSort.value = 'created_at:desc'
  currentPage.value = 1
  cursorHistory.value = [null]
  router.push({ query: {} })
  fetchProducts()
}

// Compute visible page numbers
const visiblePages = computed(() => {
  const pages: number[] = []
  const total = totalPages.value
  const current = currentPage.value
  if (total <= 7) {
    for (let i = 1; i <= total; i++) pages.push(i)
  } else {
    pages.push(1)
    if (current > 3) pages.push(-1) // ellipsis
    const start = Math.max(2, current - 1)
    const end = Math.min(total - 1, current + 1)
    for (let i = start; i <= end; i++) pages.push(i)
    if (current < total - 2) pages.push(-1) // ellipsis
    pages.push(total)
  }
  return pages
})

onMounted(() => {
  fetchCategories()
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
            v-model="selectedSort"
            class="text-sm border border-gray-300 dark:border-gray-700 rounded-lg px-3 py-2 bg-white dark:bg-gray-900 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary focus:border-primary"
            @change="onSortChange"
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
              <div class="space-y-0.5">
                <!-- All Categories -->
                <button
                  class="w-full text-left px-3 py-2 rounded-lg text-sm transition-colors"
                  :class="selectedCategory === ''
                    ? 'bg-primary/10 text-primary font-medium'
                    : 'text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800'"
                  @click="selectedCategory = ''; applyFilters()"
                >
                  All Categories
                </button>
                <!-- Parent + children -->
                <template v-for="cat in categories" :key="cat.value">
                  <button
                    class="w-full text-left px-3 py-2 rounded-lg text-sm font-medium transition-colors"
                    :class="selectedCategory === cat.value
                      ? 'bg-primary/10 text-primary'
                      : 'text-gray-900 dark:text-white hover:bg-gray-100 dark:hover:bg-gray-800'"
                    @click="selectedCategory = cat.value; applyFilters()"
                  >
                    {{ cat.label }}
                  </button>
                  <button
                    v-for="child in cat.children"
                    :key="child.value"
                    class="w-full text-left pl-7 pr-3 py-1.5 rounded-lg text-sm transition-colors"
                    :class="selectedCategory === child.value
                      ? 'bg-primary/10 text-primary font-medium'
                      : 'text-gray-500 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800'"
                    @click="selectedCategory = child.value; applyFilters()"
                  >
                    {{ child.label }}
                  </button>
                </template>
              </div>
            </div>

            <!-- Price Range -->
            <div>
              <label class="text-sm font-semibold text-gray-900 dark:text-white mb-3 block">Price Range</label>
              <div class="flex items-center gap-2">
                <UInput
                  v-model.number="minPrice"
                  type="number"
                  placeholder="Min"
                  size="sm"
                />
                <span class="text-gray-400">-</span>
                <UInput
                  v-model.number="maxPrice"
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
          <div v-if="totalPages > 1" class="flex items-center justify-center gap-2 mt-12">
            <UButton
              icon="i-heroicons-chevron-left"
              variant="outline"
              size="sm"
              :disabled="currentPage === 1"
              @click="goToPage(currentPage - 1)"
            />
            <template v-for="page in visiblePages" :key="page">
              <span v-if="page === -1" class="px-2 text-gray-400">...</span>
              <button
                v-else
                class="min-w-[36px] h-9 rounded-lg text-sm font-medium transition-all duration-200"
                :class="page === currentPage
                  ? 'bg-primary text-white shadow-md shadow-primary/20'
                  : 'text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800'"
                @click="goToPage(page)"
              >
                {{ page }}
              </button>
            </template>
            <UButton
              icon="i-heroicons-chevron-right"
              variant="outline"
              size="sm"
              :disabled="!hasNextPage"
              @click="goToPage(currentPage + 1)"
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
