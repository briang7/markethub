<script setup lang="ts">
import { useCartStore } from '~/stores/cart'

interface Product {
  id: string
  slug: string
  name: string
  price: number
  compareAtPrice?: number | null
  rating: number
  reviewCount: number
  imageUrl: string
  vendor: {
    name: string
    slug: string
  }
}

const props = defineProps<{
  product: Product
}>()

const cartStore = useCartStore()

const isWishlisted = ref(false)
const isAdding = ref(false)

function toggleWishlist() {
  isWishlisted.value = !isWishlisted.value
}

async function quickAddToCart() {
  isAdding.value = true
  try {
    await cartStore.addToCart(props.product.id, 1, '', {
      name: props.product.name,
      image: props.product.imageUrl,
      price: props.product.price,
      stock: 99,
    })
  } catch {
    // Silently handle - error is in store
  }
  await new Promise(resolve => setTimeout(resolve, 400))
  isAdding.value = false
}

const discountPercent = computed(() => {
  if (!props.product.compareAtPrice || props.product.compareAtPrice <= props.product.price) return null
  return Math.round((1 - props.product.price / props.product.compareAtPrice) * 100)
})

function formatPrice(val: number) {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(val)
}

const stars = computed(() => {
  const full = Math.floor(props.product.rating)
  const half = props.product.rating % 1 >= 0.5 ? 1 : 0
  const empty = 5 - full - half
  return { full, half, empty }
})
</script>

<template>
  <div
    class="group relative bg-white dark:bg-gray-900 rounded-2xl border border-gray-200 dark:border-gray-800 overflow-hidden transition-all duration-300 hover:shadow-xl hover:shadow-primary/5 hover:-translate-y-1"
  >
    <!-- Image -->
    <NuxtLink :to="`/products/${product.slug}`" class="block relative aspect-square overflow-hidden bg-gray-100 dark:bg-gray-800">
      <img
        :src="product.imageUrl"
        :alt="product.name"
        class="w-full h-full object-cover transition-transform duration-500 group-hover:scale-110"
      >
      <!-- Discount badge -->
      <UBadge
        v-if="discountPercent"
        color="error"
        variant="solid"
        class="absolute top-3 left-3"
      >
        -{{ discountPercent }}%
      </UBadge>
    </NuxtLink>

    <!-- Wishlist button -->
    <button
      class="absolute top-3 right-3 w-9 h-9 rounded-full bg-white/80 dark:bg-gray-900/80 backdrop-blur-sm flex items-center justify-center transition-all duration-200 hover:scale-110 z-10"
      :class="isWishlisted ? 'text-red-500' : 'text-gray-400 hover:text-red-400'"
      @click="toggleWishlist"
    >
      <UIcon :name="isWishlisted ? 'i-heroicons-heart-solid' : 'i-heroicons-heart'" class="w-5 h-5" />
    </button>

    <!-- Quick add overlay -->
    <div class="absolute inset-x-0 bottom-[calc(50%)] translate-y-4 opacity-0 group-hover:translate-y-0 group-hover:opacity-100 transition-all duration-300 px-4 z-10 pointer-events-none group-hover:pointer-events-auto">
      <UButton
        icon="i-heroicons-shopping-cart"
        :label="isAdding ? 'Added!' : 'Quick Add'"
        :color="isAdding ? 'success' : 'primary'"
        variant="solid"
        block
        class="shadow-lg"
        :loading="isAdding"
        @click="quickAddToCart"
      />
    </div>

    <!-- Content -->
    <div class="p-4 space-y-2">
      <NuxtLink
        :to="`/vendor/${product.vendor.slug}`"
        class="text-xs font-medium text-primary hover:underline uppercase tracking-wide"
      >
        {{ product.vendor.name }}
      </NuxtLink>

      <NuxtLink :to="`/products/${product.slug}`" class="block">
        <h3 class="text-sm font-semibold text-gray-900 dark:text-white line-clamp-2 group-hover:text-primary transition-colors">
          {{ product.name }}
        </h3>
      </NuxtLink>

      <!-- Rating -->
      <div class="flex items-center gap-1">
        <div class="flex items-center">
          <UIcon
            v-for="n in stars.full"
            :key="'full-' + n"
            name="i-heroicons-star-solid"
            class="w-3.5 h-3.5 text-amber-400"
          />
          <UIcon
            v-for="n in stars.half"
            :key="'half-' + n"
            name="i-heroicons-star-solid"
            class="w-3.5 h-3.5 text-amber-400 opacity-50"
          />
          <UIcon
            v-for="n in stars.empty"
            :key="'empty-' + n"
            name="i-heroicons-star"
            class="w-3.5 h-3.5 text-gray-300 dark:text-gray-600"
          />
        </div>
        <span class="text-xs text-gray-500">({{ product.reviewCount }})</span>
      </div>

      <!-- Price -->
      <div class="flex items-center gap-2">
        <span class="text-lg font-bold text-gray-900 dark:text-white">
          {{ formatPrice(product.price) }}
        </span>
        <span
          v-if="product.compareAtPrice && product.compareAtPrice > product.price"
          class="text-sm text-gray-400 line-through"
        >
          {{ formatPrice(product.compareAtPrice) }}
        </span>
      </div>
    </div>
  </div>
</template>
