<script setup lang="ts">
import { useCartStore } from '~/stores/cart'
import { PRODUCT_QUERY, PRODUCT_REVIEWS_QUERY, PRODUCTS_QUERY } from '~/graphql/queries'

const route = useRoute()
const config = useRuntimeConfig()
const cartStore = useCartStore()

const isLoading = ref(true)
const isAddingToCart = ref(false)
const selectedImageIndex = ref(0)
const selectedVariant = ref<string | null>(null)
const quantity = ref(1)
const activeTab = ref('description')

const product = ref<any>(null)
const relatedProducts = ref<any[]>([])
const reviews = ref<any[]>([])

async function gql(query: string, variables: Record<string, any> = {}) {
  const res = await $fetch<any>(config.public.graphqlUrl as string, {
    method: 'POST',
    body: { query, variables },
  })
  return res.data
}

function mapProductCard(p: any) {
  return {
    id: p.id,
    slug: p.slug,
    name: p.name,
    price: p.price,
    compareAtPrice: p.compareAtPrice,
    rating: p.rating,
    reviewCount: p.reviewCount,
    imageUrl: p.images?.[0] || 'https://picsum.photos/seed/fallback/400/400',
    vendor: {
      name: p.vendorName || '',
      slug: (p.vendorName || '').toLowerCase().replace(/\s+/g, '-'),
    },
  }
}

async function fetchProduct() {
  isLoading.value = true
  try {
    const slug = route.params.slug as string

    // Fetch product + reviews in parallel
    const [productData, reviewsData] = await Promise.all([
      gql(PRODUCT_QUERY, { slug }),
      null, // We'll fetch reviews after we have the product ID
    ])

    const p = productData?.product
    if (!p) {
      isLoading.value = false
      return
    }

    product.value = {
      id: p.id,
      slug: p.slug,
      name: p.name,
      description: p.description,
      shortDescription: p.shortDescription,
      price: p.price,
      compareAtPrice: p.compareAtPrice,
      rating: p.rating,
      reviewCount: p.reviewCount,
      stock: p.stock,
      sku: p.sku,
      category: p.categoryName,
      categoryId: p.categoryId,
      tags: p.tags || [],
      images: p.images?.length ? p.images : ['https://picsum.photos/seed/fallback/800/800'],
      variants: (p.variants || []).map((v: any, i: number) => ({
        id: `v${i}`,
        name: v.name,
        sku: v.sku,
        price: v.price,
        stock: v.stock,
        inStock: v.stock > 0,
        attributes: v.attributes || {},
      })),
      vendor: {
        id: p.vendorId,
        name: p.vendorName,
        slug: (p.vendorName || '').toLowerCase().replace(/\s+/g, '-'),
        rating: 0,
        totalSales: 0,
        avatar: `https://api.dicebear.com/7.x/initials/svg?seed=${p.vendorName}`,
        description: '',
      },
    }

    // Set default variant
    if (product.value.variants.length > 0) {
      const firstInStock = product.value.variants.find((v: any) => v.inStock)
      selectedVariant.value = firstInStock?.id || product.value.variants[0].id
    }

    // Fetch reviews and related products in parallel
    const [revData, relatedData] = await Promise.all([
      gql(PRODUCT_REVIEWS_QUERY, { productId: p.id }),
      gql(PRODUCTS_QUERY, { first: 4, categoryId: p.categoryId }),
    ])

    if (revData?.productReviews) {
      reviews.value = revData.productReviews.map((r: any) => ({
        id: r.id,
        author: r.userName,
        rating: r.rating,
        title: r.title,
        date: r.createdAt,
        content: r.comment,
        avatar: `https://api.dicebear.com/7.x/initials/svg?seed=${r.userName}`,
      }))
    }

    if (relatedData?.products?.edges) {
      relatedProducts.value = relatedData.products.edges
        .map((e: any) => mapProductCard(e.node))
        .filter((rp: any) => rp.slug !== slug)
        .slice(0, 4)
    }
  } catch (err) {
    console.error('Failed to fetch product:', err)
  }
  isLoading.value = false
}

async function addToCart() {
  if (!product.value) return
  isAddingToCart.value = true
  try {
    const variant = product.value.variants?.find((v: any) => v.id === selectedVariant.value)
    await cartStore.addToCart(product.value.id, quantity.value, variant?.name || '', {
      name: product.value.name,
      image: product.value.images?.[0] || '',
      price: variant?.price || product.value.price,
      stock: product.value.stock,
    })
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

// Re-fetch when slug changes (navigation between products)
watch(() => route.params.slug, () => {
  selectedImageIndex.value = 0
  quantity.value = 1
  activeTab.value = 'description'
  fetchProduct()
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

    <!-- Not found -->
    <div v-else-if="!product" class="text-center py-20">
      <div class="w-20 h-20 rounded-full bg-gray-100 dark:bg-gray-800 flex items-center justify-center mx-auto mb-4">
        <UIcon name="i-heroicons-exclamation-triangle" class="w-10 h-10 text-gray-400" />
      </div>
      <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">Product not found</h3>
      <p class="text-gray-500 mb-6">The product you're looking for doesn't exist or has been removed.</p>
      <UButton label="Browse Products" to="/products" variant="outline" />
    </div>

    <!-- Product detail -->
    <div v-else class="space-y-16">
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-12">
        <!-- Image gallery -->
        <div class="space-y-4">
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
          <NuxtLink
            :to="`/vendor/${product.vendor.slug}`"
            class="inline-flex items-center gap-2 text-sm text-primary font-medium hover:underline"
          >
            <img :src="product.vendor.avatar" :alt="product.vendor.name" class="w-6 h-6 rounded-full">
            {{ product.vendor.name }}
          </NuxtLink>

          <h1 class="text-3xl font-bold text-gray-900 dark:text-white">{{ product.name }}</h1>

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
          <div v-if="product.variants.length > 0">
            <label class="text-sm font-semibold text-gray-900 dark:text-white mb-3 block">Option</label>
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
              <span class="text-primary">{{ product.category }}</span>
            </div>
            <div v-if="product.tags.length" class="flex gap-2 items-center">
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
              Reviews ({{ reviews.length }})
            </button>
          </div>
        </div>

        <div class="py-8">
          <div v-if="activeTab === 'description'" class="prose dark:prose-invert max-w-none">
            <p v-for="(paragraph, i) in product.description.split('\n\n')" :key="i" class="text-gray-600 dark:text-gray-400 whitespace-pre-line">
              {{ paragraph }}
            </p>
          </div>

          <div v-else-if="activeTab === 'reviews'" class="space-y-6">
            <div v-if="reviews.length === 0" class="text-center py-12 text-gray-500">
              No reviews yet for this product.
            </div>
            <div
              v-for="review in reviews"
              :key="review.id"
              class="p-6 rounded-xl bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-800"
            >
              <div class="flex items-start gap-4">
                <img :src="review.avatar" :alt="review.author" class="w-10 h-10 rounded-full">
                <div class="flex-1">
                  <div class="flex items-center justify-between mb-1">
                    <div>
                      <span class="font-semibold text-gray-900 dark:text-white">{{ review.author }}</span>
                      <span v-if="review.title" class="text-gray-500 ml-2">— {{ review.title }}</span>
                    </div>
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
            <UButton :to="`/vendor/${product.vendor.slug}`" label="Visit Store" variant="outline" size="sm" class="mt-3" />
          </div>
        </div>
      </div>

      <!-- Related Products -->
      <div v-if="relatedProducts.length > 0">
        <h2 class="text-2xl font-bold text-gray-900 dark:text-white mb-6">You Might Also Like</h2>
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          <ProductCard v-for="rp in relatedProducts" :key="rp.id" :product="rp" />
        </div>
      </div>
    </div>
  </div>
</template>
