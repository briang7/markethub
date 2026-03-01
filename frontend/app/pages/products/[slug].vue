<script setup lang="ts">
import { useCartStore } from '~/stores/cart'

// TODO: Wire up with actual GraphQL query via villus
// import { useQuery } from 'villus'
// import { PRODUCT_DETAIL_QUERY } from '~/graphql/queries/products'

const route = useRoute()
const cartStore = useCartStore()

const isLoading = ref(true)
const isAddingToCart = ref(false)
const selectedImageIndex = ref(0)
const selectedVariant = ref<string | null>(null)
const quantity = ref(1)
const activeTab = ref('description')

interface Review {
  id: string
  author: string
  rating: number
  date: string
  content: string
  avatar: string
}

const product = ref<any>(null)
const relatedProducts = ref<any[]>([])
const reviews = ref<Review[]>([])

async function fetchProduct() {
  isLoading.value = true
  // TODO: Replace with actual GraphQL query
  await new Promise(resolve => setTimeout(resolve, 600))

  product.value = {
    id: '1',
    slug: route.params.slug,
    name: 'Wireless Noise-Cancelling Headphones Pro',
    description: 'Experience premium sound quality with our flagship noise-cancelling headphones. Featuring advanced Active Noise Cancellation (ANC) technology, 40-hour battery life, and ultra-comfortable memory foam ear cushions. Perfect for commuters, remote workers, and audiophiles alike.\n\nKey Features:\n- 40mm custom drivers for rich, detailed sound\n- Adaptive ANC with transparency mode\n- Bluetooth 5.3 with multipoint connection\n- Foldable design with premium carrying case\n- Built-in microphone with AI noise reduction for calls',
    price: 199.99,
    compareAtPrice: 249.99,
    rating: 4.5,
    reviewCount: 128,
    stock: 24,
    sku: 'WH-PRO-001',
    category: 'Electronics',
    tags: ['headphones', 'wireless', 'noise-cancelling'],
    images: [
      'https://picsum.photos/seed/detail1/800/800',
      'https://picsum.photos/seed/detail2/800/800',
      'https://picsum.photos/seed/detail3/800/800',
      'https://picsum.photos/seed/detail4/800/800',
    ],
    variants: [
      { id: 'v1', name: 'Midnight Black', value: 'black', inStock: true },
      { id: 'v2', name: 'Pearl White', value: 'white', inStock: true },
      { id: 'v3', name: 'Navy Blue', value: 'blue', inStock: false },
    ],
    vendor: {
      id: 'vendor-1',
      name: 'AudioTech',
      slug: 'audiotech',
      rating: 4.7,
      totalSales: 1250,
      avatar: 'https://picsum.photos/seed/vendor1/100/100',
      description: 'Premium audio equipment for discerning listeners.',
    },
  }

  reviews.value = [
    {
      id: 'r1',
      author: 'Sarah M.',
      rating: 5,
      date: '2026-02-15',
      content: 'Best headphones I\'ve ever owned. The noise cancellation is incredible and the sound quality is superb. Battery life is exactly as advertised.',
      avatar: 'https://picsum.photos/seed/avatar1/50/50',
    },
    {
      id: 'r2',
      author: 'James K.',
      rating: 4,
      date: '2026-02-10',
      content: 'Great sound and very comfortable. Only minor issue is the Bluetooth occasionally drops when far from the device. Otherwise excellent.',
      avatar: 'https://picsum.photos/seed/avatar2/50/50',
    },
    {
      id: 'r3',
      author: 'Olivia P.',
      rating: 5,
      date: '2026-01-28',
      content: 'Worth every penny. I use them daily for work calls and music. The transparency mode is a nice touch for quick conversations.',
      avatar: 'https://picsum.photos/seed/avatar3/50/50',
    },
  ]

  relatedProducts.value = Array.from({ length: 4 }, (_, i) => ({
    id: `related-${i}`,
    slug: `related-product-${i}`,
    name: [`Studio Monitor Headphones`, `Bluetooth Speaker`, `USB-C DAC`, `Wireless Earbuds`][i],
    price: [149.99, 79.99, 59.99, 129.99][i],
    compareAtPrice: i === 0 ? 179.99 : null,
    rating: [4.3, 4.6, 4.1, 4.7][i],
    reviewCount: [45, 89, 23, 156][i],
    imageUrl: `https://picsum.photos/seed/related${i}/400/400`,
    vendor: { name: 'AudioTech', slug: 'audiotech' },
  }))

  selectedVariant.value = product.value.variants[0]?.id || null
  isLoading.value = false
}

async function addToCart() {
  if (!product.value) return
  isAddingToCart.value = true
  try {
    const variant = product.value.variants?.find((v: any) => v.id === selectedVariant.value)
    await cartStore.addToCart(product.value.id, quantity.value, variant?.name || '')
  } catch {
    // Error is stored in cartStore.error
  }
  await new Promise(resolve => setTimeout(resolve, 500))
  isAddingToCart.value = false
}

function formatPrice(val: number) {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(val)
}

function formatDate(d: string) {
  return new Date(d).toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric' })
}

const discountPercent = computed(() => {
  if (!product.value?.compareAtPrice || product.value.compareAtPrice <= product.value.price) return null
  return Math.round((1 - product.value.price / product.value.compareAtPrice) * 100)
})

onMounted(() => {
  fetchProduct()
})
</script>

<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
    <!-- Breadcrumb -->
    <nav class="flex items-center gap-2 text-sm text-gray-500 mb-8">
      <NuxtLink to="/" class="hover:text-primary transition-colors">Home</NuxtLink>
      <UIcon name="i-heroicons-chevron-right" class="w-3 h-3" />
      <NuxtLink to="/products" class="hover:text-primary transition-colors">Products</NuxtLink>
      <UIcon name="i-heroicons-chevron-right" class="w-3 h-3" />
      <span class="text-gray-900 dark:text-white">{{ product?.name || '...' }}</span>
    </nav>

    <!-- Loading skeleton -->
    <div v-if="isLoading" class="grid grid-cols-1 lg:grid-cols-2 gap-12">
      <div class="space-y-4">
        <USkeleton class="aspect-square rounded-2xl w-full" />
        <div class="grid grid-cols-4 gap-3">
          <USkeleton v-for="n in 4" :key="n" class="aspect-square rounded-xl" />
        </div>
      </div>
      <div class="space-y-6">
        <USkeleton class="h-4 w-1/4" />
        <USkeleton class="h-8 w-3/4" />
        <USkeleton class="h-6 w-1/3" />
        <div class="space-y-2">
          <USkeleton v-for="n in 4" :key="n" class="h-4 w-full" />
        </div>
        <USkeleton class="h-12 w-full" />
      </div>
    </div>

    <!-- Product detail -->
    <div v-else-if="product" class="space-y-16">
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-12">
        <!-- Image gallery -->
        <div class="space-y-4">
          <!-- Main image -->
          <div class="relative aspect-square rounded-2xl overflow-hidden bg-gray-100 dark:bg-gray-800">
            <Transition
              mode="out-in"
              enter-active-class="transition-all duration-300 ease-out"
              enter-from-class="opacity-0 scale-95"
              enter-to-class="opacity-100 scale-100"
              leave-active-class="transition-all duration-200 ease-in"
              leave-from-class="opacity-100 scale-100"
              leave-to-class="opacity-0 scale-95"
            >
              <img
                :key="selectedImageIndex"
                :src="product.images[selectedImageIndex]"
                :alt="product.name"
                class="w-full h-full object-cover"
              >
            </Transition>
            <UBadge
              v-if="discountPercent"
              color="error"
              variant="solid"
              class="absolute top-4 left-4 text-base px-3 py-1"
            >
              -{{ discountPercent }}% OFF
            </UBadge>
          </div>

          <!-- Thumbnails -->
          <div class="grid grid-cols-4 gap-3">
            <button
              v-for="(img, i) in product.images"
              :key="i"
              class="aspect-square rounded-xl overflow-hidden border-2 transition-all duration-200 hover:opacity-80"
              :class="selectedImageIndex === i
                ? 'border-primary ring-2 ring-primary/20'
                : 'border-transparent'"
              @click="selectedImageIndex = Number(i)"
            >
              <img :src="img" :alt="`${product.name} ${Number(i) + 1}`" class="w-full h-full object-cover">
            </button>
          </div>
        </div>

        <!-- Product info -->
        <div class="space-y-6">
          <!-- Vendor -->
          <NuxtLink
            :to="`/vendor/${product.vendor.slug}`"
            class="inline-flex items-center gap-2 text-sm text-primary font-medium hover:underline"
          >
            <img :src="product.vendor.avatar" :alt="product.vendor.name" class="w-6 h-6 rounded-full">
            {{ product.vendor.name }}
          </NuxtLink>

          <!-- Name -->
          <h1 class="text-3xl font-bold text-gray-900 dark:text-white">{{ product.name }}</h1>

          <!-- Rating -->
          <div class="flex items-center gap-3">
            <div class="flex items-center gap-0.5">
              <UIcon
                v-for="s in 5"
                :key="s"
                :name="s <= Math.floor(product.rating) ? 'i-heroicons-star-solid' : 'i-heroicons-star'"
                class="w-5 h-5"
                :class="s <= Math.floor(product.rating) ? 'text-amber-400' : 'text-gray-300 dark:text-gray-600'"
              />
            </div>
            <span class="text-sm text-gray-500">
              {{ product.rating }} ({{ product.reviewCount }} reviews)
            </span>
          </div>

          <!-- Price -->
          <div class="flex items-baseline gap-3">
            <span class="text-4xl font-bold text-gray-900 dark:text-white">
              {{ formatPrice(product.price) }}
            </span>
            <span
              v-if="product.compareAtPrice && product.compareAtPrice > product.price"
              class="text-xl text-gray-400 line-through"
            >
              {{ formatPrice(product.compareAtPrice) }}
            </span>
            <UBadge v-if="discountPercent" color="success" variant="subtle">
              Save {{ discountPercent }}%
            </UBadge>
          </div>

          <!-- Variants -->
          <div v-if="product.variants && product.variants.length > 0">
            <label class="text-sm font-semibold text-gray-900 dark:text-white mb-3 block">Color</label>
            <div class="flex flex-wrap gap-2">
              <button
                v-for="variant in product.variants"
                :key="variant.id"
                class="px-4 py-2 rounded-xl text-sm font-medium border-2 transition-all duration-200"
                :class="[
                  selectedVariant === variant.id
                    ? 'border-primary bg-primary/5 text-primary'
                    : 'border-gray-200 dark:border-gray-700 text-gray-700 dark:text-gray-300 hover:border-gray-300',
                  !variant.inStock && 'opacity-40 cursor-not-allowed line-through',
                ]"
                :disabled="!variant.inStock"
                @click="selectedVariant = variant.id"
              >
                {{ variant.name }}
                <span v-if="!variant.inStock" class="text-xs ml-1">(Out of stock)</span>
              </button>
            </div>
          </div>

          <!-- Quantity -->
          <div>
            <label class="text-sm font-semibold text-gray-900 dark:text-white mb-3 block">Quantity</label>
            <div class="flex items-center gap-3">
              <div class="flex items-center border border-gray-200 dark:border-gray-700 rounded-xl overflow-hidden">
                <button
                  class="px-3 py-2 hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors disabled:opacity-40"
                  :disabled="quantity <= 1"
                  @click="quantity--"
                >
                  <UIcon name="i-heroicons-minus" class="w-4 h-4" />
                </button>
                <span class="px-4 py-2 text-center min-w-[3rem] text-sm font-medium border-x border-gray-200 dark:border-gray-700">
                  {{ quantity }}
                </span>
                <button
                  class="px-3 py-2 hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors"
                  @click="quantity++"
                >
                  <UIcon name="i-heroicons-plus" class="w-4 h-4" />
                </button>
              </div>
              <span class="text-sm text-gray-500">{{ product.stock }} in stock</span>
            </div>
          </div>

          <!-- Add to cart -->
          <div class="flex gap-3 pt-2">
            <UButton
              :label="isAddingToCart ? 'Added to Cart!' : 'Add to Cart'"
              :icon="isAddingToCart ? 'i-heroicons-check' : 'i-heroicons-shopping-cart'"
              :color="isAddingToCart ? 'success' : 'primary'"
              size="lg"
              class="flex-1"
              :loading="isAddingToCart"
              @click="addToCart"
            />
            <UButton
              icon="i-heroicons-heart"
              variant="outline"
              size="lg"
              aria-label="Add to wishlist"
            />
            <UButton
              icon="i-heroicons-share"
              variant="outline"
              size="lg"
              aria-label="Share"
            />
          </div>

          <!-- Meta info -->
          <div class="border-t border-gray-200 dark:border-gray-800 pt-4 space-y-2 text-sm text-gray-500">
            <div class="flex gap-2">
              <span class="font-medium text-gray-700 dark:text-gray-300">SKU:</span>
              <span>{{ product.sku }}</span>
            </div>
            <div class="flex gap-2">
              <span class="font-medium text-gray-700 dark:text-gray-300">Category:</span>
              <NuxtLink :to="`/products?category=${product.category.toLowerCase()}`" class="text-primary hover:underline">
                {{ product.category }}
              </NuxtLink>
            </div>
            <div class="flex gap-2 items-center">
              <span class="font-medium text-gray-700 dark:text-gray-300">Tags:</span>
              <div class="flex gap-1">
                <UBadge v-for="tag in product.tags" :key="tag" variant="subtle" size="sm">
                  {{ tag }}
                </UBadge>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Tabs: Description / Reviews -->
      <div>
        <div class="border-b border-gray-200 dark:border-gray-800">
          <div class="flex gap-8">
            <button
              class="pb-3 text-sm font-semibold border-b-2 transition-colors"
              :class="activeTab === 'description'
                ? 'border-primary text-primary'
                : 'border-transparent text-gray-500 hover:text-gray-700 dark:hover:text-gray-300'"
              @click="activeTab = 'description'"
            >
              Description
            </button>
            <button
              class="pb-3 text-sm font-semibold border-b-2 transition-colors"
              :class="activeTab === 'reviews'
                ? 'border-primary text-primary'
                : 'border-transparent text-gray-500 hover:text-gray-700 dark:hover:text-gray-300'"
              @click="activeTab = 'reviews'"
            >
              Reviews ({{ product.reviewCount }})
            </button>
          </div>
        </div>

        <div class="py-8">
          <!-- Description tab -->
          <div v-if="activeTab === 'description'" class="prose dark:prose-invert max-w-none">
            <p v-for="(paragraph, i) in product.description.split('\n\n')" :key="i" class="text-gray-600 dark:text-gray-400 whitespace-pre-line">
              {{ paragraph }}
            </p>
          </div>

          <!-- Reviews tab -->
          <div v-else-if="activeTab === 'reviews'" class="space-y-6">
            <div
              v-for="review in reviews"
              :key="review.id"
              class="p-6 rounded-xl bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-800"
            >
              <div class="flex items-start gap-4">
                <img :src="review.avatar" :alt="review.author" class="w-10 h-10 rounded-full">
                <div class="flex-1">
                  <div class="flex items-center justify-between mb-1">
                    <span class="font-semibold text-gray-900 dark:text-white">{{ review.author }}</span>
                    <span class="text-xs text-gray-500">{{ formatDate(review.date) }}</span>
                  </div>
                  <div class="flex items-center gap-0.5 mb-3">
                    <UIcon
                      v-for="s in 5"
                      :key="s"
                      :name="s <= review.rating ? 'i-heroicons-star-solid' : 'i-heroicons-star'"
                      class="w-4 h-4"
                      :class="s <= review.rating ? 'text-amber-400' : 'text-gray-300 dark:text-gray-600'"
                    />
                  </div>
                  <p class="text-gray-600 dark:text-gray-400 text-sm leading-relaxed">{{ review.content }}</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Vendor info card -->
      <div class="bg-gray-50 dark:bg-gray-900 rounded-2xl border border-gray-200 dark:border-gray-800 p-8">
        <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">About the Seller</h3>
        <div class="flex items-start gap-4">
          <img :src="product.vendor.avatar" :alt="product.vendor.name" class="w-16 h-16 rounded-xl object-cover">
          <div class="flex-1">
            <NuxtLink :to="`/vendor/${product.vendor.slug}`" class="text-lg font-semibold text-gray-900 dark:text-white hover:text-primary transition-colors">
              {{ product.vendor.name }}
            </NuxtLink>
            <div class="flex items-center gap-4 mt-1 text-sm text-gray-500">
              <span class="flex items-center gap-1">
                <UIcon name="i-heroicons-star-solid" class="w-4 h-4 text-amber-400" />
                {{ product.vendor.rating }}
              </span>
              <span>{{ product.vendor.totalSales.toLocaleString() }} sales</span>
            </div>
            <p class="text-sm text-gray-600 dark:text-gray-400 mt-2">{{ product.vendor.description }}</p>
            <UButton :to="`/vendor/${product.vendor.slug}`" label="Visit Store" variant="outline" size="sm" class="mt-3" />
          </div>
        </div>
      </div>

      <!-- Related Products -->
      <div>
        <h2 class="text-2xl font-bold text-gray-900 dark:text-white mb-6">You Might Also Like</h2>
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          <ProductCard v-for="rp in relatedProducts" :key="rp.id" :product="rp" />
        </div>
      </div>
    </div>
  </div>
</template>
