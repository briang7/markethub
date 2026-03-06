<script setup lang="ts">
import { MY_WISHLIST_QUERY } from '~/graphql/queries'
import { TOGGLE_WISHLIST } from '~/graphql/mutations'
import { useAuthStore } from '~/stores/auth'

const config = useRuntimeConfig()
const authStore = useAuthStore()
const isLoading = ref(true)

interface WishlistProduct {
  id: string
  name: string
  slug: string
  shortDescription: string
  vendorName: string
  imageUrl: string
  price: number
  compareAtPrice: number | null
  stock: number
  rating: number
  reviewCount: number
}

const products = ref<WishlistProduct[]>([])
const removingId = ref<string | null>(null)

async function fetchWishlist() {
  isLoading.value = true
  try {
    const headers: Record<string, string> = { 'Content-Type': 'application/json' }
    if (authStore.accessToken) headers.Authorization = `Bearer ${authStore.accessToken}`

    const res = await $fetch<any>(config.public.graphqlUrl as string, {
      method: 'POST',
      headers,
      body: { query: MY_WISHLIST_QUERY },
    })

    if (res.data?.myWishlist) {
      products.value = res.data.myWishlist.map((p: any) => ({
        id: p.id,
        name: p.name,
        slug: p.slug,
        shortDescription: p.shortDescription || '',
        vendorName: p.vendorName || '',
        imageUrl: p.images?.[0] || `https://picsum.photos/seed/${p.slug}/400/400`,
        price: p.price,
        compareAtPrice: p.compareAtPrice,
        stock: p.stock,
        rating: p.rating,
        reviewCount: p.reviewCount,
      }))
    }
  } catch {
    // Handle error
  } finally {
    isLoading.value = false
  }
}

async function removeFromWishlist(productId: string) {
  removingId.value = productId
  try {
    const headers: Record<string, string> = { 'Content-Type': 'application/json' }
    if (authStore.accessToken) headers.Authorization = `Bearer ${authStore.accessToken}`

    await $fetch<any>(config.public.graphqlUrl as string, {
      method: 'POST',
      headers,
      body: { query: TOGGLE_WISHLIST, variables: { productId } },
    })

    products.value = products.value.filter(p => p.id !== productId)
  } catch {
    // Handle error
  } finally {
    removingId.value = null
  }
}

function formatPrice(val: number) {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(val)
}

function discount(product: WishlistProduct) {
  if (!product.compareAtPrice || product.compareAtPrice <= product.price) return 0
  return Math.round(((product.compareAtPrice - product.price) / product.compareAtPrice) * 100)
}

onMounted(() => {
  fetchWishlist()
})
</script>

<template>
  <div class="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
    <!-- Header -->
    <div class="flex items-center justify-between mb-8">
      <div>
        <h1 class="text-3xl font-bold text-gray-900 dark:text-white">Wishlist</h1>
        <p class="text-gray-500 mt-1">
          {{ isLoading ? '' : `${products.length} saved item${products.length !== 1 ? 's' : ''}` }}
        </p>
      </div>
      <UButton label="Back to Account" to="/account" variant="outline" icon="i-heroicons-arrow-left" />
    </div>

    <!-- Loading skeleton -->
    <div v-if="isLoading" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
      <div
        v-for="n in 8"
        :key="n"
        class="rounded-2xl border border-gray-200 dark:border-gray-800 overflow-hidden"
      >
        <USkeleton class="aspect-square w-full" />
        <div class="p-4 space-y-3">
          <USkeleton class="h-3 w-1/3" />
          <USkeleton class="h-4 w-3/4" />
          <USkeleton class="h-5 w-1/4" />
        </div>
      </div>
    </div>

    <!-- Empty state -->
    <div v-else-if="products.length === 0" class="text-center py-20">
      <div class="w-20 h-20 rounded-full bg-gray-100 dark:bg-gray-800 flex items-center justify-center mx-auto mb-4">
        <UIcon name="i-heroicons-heart" class="w-10 h-10 text-gray-400" />
      </div>
      <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">Your wishlist is empty</h3>
      <p class="text-gray-500 mb-6">Browse products and save your favorites for later.</p>
      <UButton label="Browse Products" to="/products" icon="i-heroicons-arrow-right" trailing />
    </div>

    <!-- Wishlist grid -->
    <div v-else class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
      <div
        v-for="(product, i) in products"
        :key="product.id"
        class="group rounded-2xl bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 overflow-hidden transition-all duration-300 hover:shadow-lg hover:-translate-y-0.5 animate-fade-in-up"
        :style="{ animationDelay: `${i * 80}ms` }"
      >
        <!-- Image -->
        <NuxtLink :to="`/products/${product.slug}`" class="block relative aspect-square overflow-hidden">
          <img
            :src="product.imageUrl"
            :alt="product.name"
            class="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
          >
          <!-- Discount badge -->
          <div v-if="discount(product)" class="absolute top-3 left-3">
            <span class="px-2 py-1 rounded-full bg-red-500 text-white text-xs font-bold">
              -{{ discount(product) }}%
            </span>
          </div>
          <!-- Out of stock overlay -->
          <div v-if="product.stock === 0" class="absolute inset-0 bg-black/40 flex items-center justify-center">
            <span class="px-3 py-1.5 rounded-full bg-gray-900/80 text-white text-sm font-medium">Out of Stock</span>
          </div>
        </NuxtLink>

        <!-- Info -->
        <div class="p-4">
          <p class="text-xs text-gray-500 mb-1">{{ product.vendorName }}</p>
          <NuxtLink :to="`/products/${product.slug}`">
            <h3 class="font-medium text-gray-900 dark:text-white text-sm line-clamp-2 hover:text-primary transition-colors">
              {{ product.name }}
            </h3>
          </NuxtLink>

          <!-- Rating -->
          <div v-if="product.rating > 0" class="flex items-center gap-1 mt-2">
            <UIcon name="i-heroicons-star-solid" class="w-3.5 h-3.5 text-amber-400" />
            <span class="text-xs text-gray-600 dark:text-gray-400">
              {{ product.rating.toFixed(1) }} ({{ product.reviewCount }})
            </span>
          </div>

          <!-- Price -->
          <div class="flex items-center gap-2 mt-2">
            <span class="text-lg font-bold text-gray-900 dark:text-white">{{ formatPrice(product.price) }}</span>
            <span v-if="product.compareAtPrice && product.compareAtPrice > product.price" class="text-sm text-gray-400 line-through">
              {{ formatPrice(product.compareAtPrice) }}
            </span>
          </div>

          <!-- Actions -->
          <div class="flex items-center gap-2 mt-3">
            <UButton
              v-if="product.stock > 0"
              label="Add to Cart"
              size="sm"
              block
              icon="i-heroicons-shopping-cart"
              :to="`/products/${product.slug}`"
            />
            <UButton
              icon="i-heroicons-trash"
              variant="ghost"
              color="error"
              size="sm"
              :loading="removingId === product.id"
              aria-label="Remove from wishlist"
              @click="removeFromWishlist(product.id)"
            />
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
