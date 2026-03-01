<script setup lang="ts">
// TODO: Wire up with actual GraphQL query via villus
// import { useQuery, useMutation } from 'villus'
// import { SELLER_PRODUCTS_QUERY, TOGGLE_PRODUCT_STATUS, DELETE_PRODUCT } from '~/graphql/queries/seller'

definePageMeta({
  layout: 'seller',
})

const isLoading = ref(true)
const showAddModal = ref(false)
const searchQuery = ref('')
const statusFilter = ref('all')
const selectedProducts = ref<string[]>([])

interface SellerProduct {
  id: string
  name: string
  slug: string
  price: number
  stock: number
  status: 'active' | 'draft' | 'archived'
  category: string
  imageUrl: string
  sales: number
  rating: number
  reviewCount: number
  createdAt: string
}

const products = ref<SellerProduct[]>([])

const statusOptions = [
  { value: 'all', label: 'All Status' },
  { value: 'active', label: 'Active' },
  { value: 'draft', label: 'Draft' },
  { value: 'archived', label: 'Archived' },
]

const statusColors: Record<string, string> = {
  active: 'success',
  draft: 'warning',
  archived: 'gray',
}

// New product form
const newProduct = reactive({
  name: '',
  description: '',
  price: 0,
  compareAtPrice: 0,
  category: '',
  stock: 0,
  sku: '',
  tags: '',
})

async function fetchProducts() {
  isLoading.value = true
  // TODO: Replace with actual GraphQL query
  await new Promise(resolve => setTimeout(resolve, 700))

  products.value = [
    { id: 'sp1', name: 'Wireless Headphones Pro', slug: 'wireless-headphones-pro', price: 199.99, stock: 24, status: 'active', category: 'Electronics', imageUrl: 'https://picsum.photos/seed/sp1/100/100', sales: 128, rating: 4.5, reviewCount: 89, createdAt: '2025-11-15' },
    { id: 'sp2', name: 'Studio Monitor Speakers', slug: 'studio-monitor-speakers', price: 349.99, stock: 12, status: 'active', category: 'Electronics', imageUrl: 'https://picsum.photos/seed/sp2/100/100', sales: 45, rating: 4.8, reviewCount: 32, createdAt: '2025-12-01' },
    { id: 'sp3', name: 'Bluetooth Portable Speaker', slug: 'bluetooth-portable-speaker', price: 79.99, stock: 56, status: 'active', category: 'Electronics', imageUrl: 'https://picsum.photos/seed/sp3/100/100', sales: 234, rating: 4.6, reviewCount: 156, createdAt: '2025-10-20' },
    { id: 'sp4', name: 'USB-C Audio DAC', slug: 'usb-c-audio-dac', price: 59.99, stock: 0, status: 'draft', category: 'Electronics', imageUrl: 'https://picsum.photos/seed/sp4/100/100', sales: 0, rating: 0, reviewCount: 0, createdAt: '2026-02-28' },
    { id: 'sp5', name: 'In-Ear Monitor Set', slug: 'in-ear-monitor-set', price: 149.99, stock: 18, status: 'active', category: 'Electronics', imageUrl: 'https://picsum.photos/seed/sp5/100/100', sales: 67, rating: 4.7, reviewCount: 45, createdAt: '2026-01-10' },
    { id: 'sp6', name: 'Portable Headphone Amp', slug: 'portable-headphone-amp', price: 89.99, stock: 8, status: 'active', category: 'Electronics', imageUrl: 'https://picsum.photos/seed/sp6/100/100', sales: 34, rating: 4.3, reviewCount: 12, createdAt: '2025-09-05' },
    { id: 'sp7', name: 'Condenser Microphone Bundle', slug: 'condenser-microphone-bundle', price: 129.99, stock: 0, status: 'archived', category: 'Electronics', imageUrl: 'https://picsum.photos/seed/sp7/100/100', sales: 89, rating: 4.9, reviewCount: 67, createdAt: '2025-06-15' },
    { id: 'sp8', name: 'Audio Interface Pro', slug: 'audio-interface-pro', price: 219.99, stock: 6, status: 'active', category: 'Electronics', imageUrl: 'https://picsum.photos/seed/sp8/100/100', sales: 78, rating: 4.4, reviewCount: 34, createdAt: '2025-08-20' },
  ]

  isLoading.value = false
}

const filteredProducts = computed(() => {
  let result = products.value

  if (statusFilter.value !== 'all') {
    result = result.filter(p => p.status === statusFilter.value)
  }

  if (searchQuery.value) {
    const q = searchQuery.value.toLowerCase()
    result = result.filter(p =>
      p.name.toLowerCase().includes(q) || p.category.toLowerCase().includes(q),
    )
  }

  return result
})

async function toggleStatus(product: SellerProduct) {
  const newStatus = product.status === 'active' ? 'draft' : 'active'
  // TODO: Replace with actual GraphQL mutation
  product.status = newStatus
}

async function archiveProduct(product: SellerProduct) {
  // TODO: Replace with actual GraphQL mutation
  product.status = 'archived'
}

async function handleAddProduct() {
  // TODO: Replace with actual GraphQL mutation
  showAddModal.value = false
  // Reset form
  Object.assign(newProduct, { name: '', description: '', price: 0, compareAtPrice: 0, category: '', stock: 0, sku: '', tags: '' })
}

function formatPrice(val: number) {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(val)
}

function formatDate(d: string) {
  return new Date(d).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
}

function toggleSelect(id: string) {
  const idx = selectedProducts.value.indexOf(id)
  if (idx >= 0) {
    selectedProducts.value.splice(idx, 1)
  } else {
    selectedProducts.value.push(id)
  }
}

const allSelected = computed(() => selectedProducts.value.length === filteredProducts.value.length && filteredProducts.value.length > 0)

function toggleSelectAll() {
  if (allSelected.value) {
    selectedProducts.value = []
  } else {
    selectedProducts.value = filteredProducts.value.map(p => p.id)
  }
}

onMounted(() => {
  fetchProducts()
})
</script>

<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-3xl font-bold text-gray-900 dark:text-white">Products</h1>
        <p class="text-gray-500 mt-1">Manage your product catalog</p>
      </div>
      <UButton
        label="Add Product"
        icon="i-heroicons-plus"
        size="lg"
        @click="showAddModal = true"
      />
    </div>

    <!-- Filters -->
    <div class="flex flex-col sm:flex-row items-start sm:items-center gap-4">
      <UInput
        v-model="searchQuery"
        placeholder="Search products..."
        icon="i-heroicons-magnifying-glass"
        class="w-full sm:w-72"
      />
      <div class="flex items-center gap-2">
        <button
          v-for="opt in statusOptions"
          :key="opt.value"
          class="px-3 py-1.5 rounded-lg text-sm font-medium transition-colors"
          :class="statusFilter === opt.value
            ? 'bg-primary text-white'
            : 'bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-400 hover:bg-gray-200 dark:hover:bg-gray-700'"
          @click="statusFilter = opt.value"
        >
          {{ opt.label }}
        </button>
      </div>
    </div>

    <!-- Bulk actions -->
    <Transition
      enter-active-class="transition-all duration-200 ease-out"
      enter-from-class="opacity-0 -translate-y-2"
      enter-to-class="opacity-100 translate-y-0"
      leave-active-class="transition-all duration-150 ease-in"
      leave-from-class="opacity-100 translate-y-0"
      leave-to-class="opacity-0 -translate-y-2"
    >
      <div
        v-if="selectedProducts.length > 0"
        class="flex items-center gap-3 p-3 rounded-xl bg-primary/5 border border-primary/20"
      >
        <span class="text-sm font-medium text-primary">{{ selectedProducts.length }} selected</span>
        <UButton label="Archive" variant="outline" size="xs" color="warning" icon="i-heroicons-archive-box" />
        <UButton label="Delete" variant="outline" size="xs" color="error" icon="i-heroicons-trash" />
        <UButton label="Clear" variant="ghost" size="xs" @click="selectedProducts = []" />
      </div>
    </Transition>

    <!-- Loading skeleton -->
    <div v-if="isLoading" class="rounded-2xl border border-gray-200 dark:border-gray-800 overflow-hidden">
      <div class="p-4 space-y-4">
        <USkeleton v-for="n in 6" :key="n" class="h-16 w-full" />
      </div>
    </div>

    <!-- Products table -->
    <div v-else class="rounded-2xl bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 overflow-hidden">
      <div v-if="filteredProducts.length === 0" class="text-center py-16">
        <UIcon name="i-heroicons-cube" class="w-12 h-12 text-gray-400 mx-auto mb-3" />
        <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-1">No products found</h3>
        <p class="text-gray-500 text-sm">{{ searchQuery ? 'Try a different search term.' : 'Add your first product to get started.' }}</p>
      </div>

      <div v-else class="overflow-x-auto">
        <table class="w-full">
          <thead>
            <tr class="border-b border-gray-200 dark:border-gray-800">
              <th class="px-4 py-3 w-10">
                <input
                  type="checkbox"
                  :checked="allSelected"
                  class="rounded border-gray-300 text-primary focus:ring-primary"
                  @change="toggleSelectAll"
                >
              </th>
              <th class="text-left text-xs font-semibold text-gray-500 uppercase tracking-wider px-4 py-3">Product</th>
              <th class="text-left text-xs font-semibold text-gray-500 uppercase tracking-wider px-4 py-3">Status</th>
              <th class="text-left text-xs font-semibold text-gray-500 uppercase tracking-wider px-4 py-3">Price</th>
              <th class="text-left text-xs font-semibold text-gray-500 uppercase tracking-wider px-4 py-3">Stock</th>
              <th class="text-left text-xs font-semibold text-gray-500 uppercase tracking-wider px-4 py-3">Sales</th>
              <th class="text-left text-xs font-semibold text-gray-500 uppercase tracking-wider px-4 py-3">Rating</th>
              <th class="text-right text-xs font-semibold text-gray-500 uppercase tracking-wider px-4 py-3">Actions</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-gray-200 dark:divide-gray-800">
            <tr
              v-for="product in filteredProducts"
              :key="product.id"
              class="hover:bg-gray-50 dark:hover:bg-gray-800/50 transition-colors"
              :class="selectedProducts.includes(product.id) && 'bg-primary/5'"
            >
              <td class="px-4 py-3">
                <input
                  type="checkbox"
                  :checked="selectedProducts.includes(product.id)"
                  class="rounded border-gray-300 text-primary focus:ring-primary"
                  @change="toggleSelect(product.id)"
                >
              </td>
              <td class="px-4 py-3">
                <div class="flex items-center gap-3">
                  <img :src="product.imageUrl" :alt="product.name" class="w-10 h-10 rounded-lg object-cover">
                  <div>
                    <p class="font-medium text-gray-900 dark:text-white text-sm">{{ product.name }}</p>
                    <p class="text-xs text-gray-500">{{ product.category }} &middot; {{ formatDate(product.createdAt) }}</p>
                  </div>
                </div>
              </td>
              <td class="px-4 py-3">
                <button @click="toggleStatus(product)">
                  <UBadge
                    :color="(statusColors[product.status] as any) || 'gray'"
                    variant="subtle"
                    size="sm"
                    class="cursor-pointer hover:opacity-80 transition-opacity"
                  >
                    {{ product.status.charAt(0).toUpperCase() + product.status.slice(1) }}
                  </UBadge>
                </button>
              </td>
              <td class="px-4 py-3 text-sm font-semibold text-gray-900 dark:text-white">
                {{ formatPrice(product.price) }}
              </td>
              <td class="px-4 py-3">
                <span
                  class="text-sm font-medium"
                  :class="product.stock === 0 ? 'text-red-500' : product.stock < 10 ? 'text-amber-500' : 'text-gray-900 dark:text-white'"
                >
                  {{ product.stock === 0 ? 'Out of stock' : product.stock }}
                </span>
              </td>
              <td class="px-4 py-3 text-sm text-gray-600 dark:text-gray-400">
                {{ product.sales }}
              </td>
              <td class="px-4 py-3">
                <div v-if="product.rating > 0" class="flex items-center gap-1 text-sm">
                  <UIcon name="i-heroicons-star-solid" class="w-3.5 h-3.5 text-amber-400" />
                  <span class="text-gray-900 dark:text-white font-medium">{{ product.rating }}</span>
                  <span class="text-gray-500">({{ product.reviewCount }})</span>
                </div>
                <span v-else class="text-xs text-gray-400">No reviews</span>
              </td>
              <td class="px-4 py-3 text-right">
                <div class="flex items-center justify-end gap-1">
                  <UButton
                    icon="i-heroicons-pencil-square"
                    variant="ghost"
                    size="xs"
                    :to="`/seller/products/${product.slug}`"
                    aria-label="Edit"
                  />
                  <UButton
                    icon="i-heroicons-archive-box"
                    variant="ghost"
                    size="xs"
                    color="warning"
                    aria-label="Archive"
                    @click="archiveProduct(product)"
                  />
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Add Product Modal -->
    <UModal v-model:open="showAddModal" title="Add New Product" description="Create a new product listing">
      <template #body>
        <form class="space-y-4" @submit.prevent="handleAddProduct">
          <div>
            <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">Product Name</label>
            <UInput v-model="newProduct.name" placeholder="e.g. Wireless Headphones Pro" />
          </div>

          <div>
            <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">Description</label>
            <textarea
              v-model="newProduct.description"
              rows="3"
              class="w-full rounded-lg border border-gray-300 dark:border-gray-700 bg-white dark:bg-gray-900 px-3 py-2 text-sm text-gray-900 dark:text-white focus:ring-2 focus:ring-primary focus:border-primary"
              placeholder="Describe your product..."
            />
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">Price</label>
              <UInput v-model.number="newProduct.price" type="number" placeholder="0.00" icon="i-heroicons-currency-dollar" />
            </div>
            <div>
              <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">Compare at Price</label>
              <UInput v-model.number="newProduct.compareAtPrice" type="number" placeholder="0.00" icon="i-heroicons-currency-dollar" />
            </div>
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">Category</label>
              <UInput v-model="newProduct.category" placeholder="e.g. Electronics" />
            </div>
            <div>
              <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">SKU</label>
              <UInput v-model="newProduct.sku" placeholder="e.g. WH-PRO-001" />
            </div>
          </div>

          <div>
            <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">Stock Quantity</label>
            <UInput v-model.number="newProduct.stock" type="number" placeholder="0" />
          </div>

          <div>
            <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">Tags (comma-separated)</label>
            <UInput v-model="newProduct.tags" placeholder="wireless, audio, headphones" />
          </div>

          <!-- Image upload placeholder -->
          <div>
            <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">Product Images</label>
            <div class="border-2 border-dashed border-gray-300 dark:border-gray-700 rounded-xl p-8 text-center hover:border-primary/50 transition-colors cursor-pointer">
              <UIcon name="i-heroicons-photo" class="w-8 h-8 text-gray-400 mx-auto mb-2" />
              <p class="text-sm text-gray-500">Click or drag to upload images</p>
              <p class="text-xs text-gray-400 mt-1">PNG, JPG, WEBP up to 5MB each</p>
            </div>
          </div>
        </form>
      </template>

      <template #footer>
        <div class="flex justify-end gap-3">
          <UButton label="Cancel" variant="outline" @click="showAddModal = false" />
          <UButton label="Create Product" icon="i-heroicons-plus" @click="handleAddProduct" />
        </div>
      </template>
    </UModal>
  </div>
</template>
