<script setup lang="ts">
// TODO: Wire up with actual GraphQL query via villus
// import { useQuery } from 'villus'
// import { FEATURED_PRODUCTS } from '~/graphql/queries/products'

const isLoaded = ref(false)

const categories = [
  { name: 'Electronics', icon: 'i-heroicons-cpu-chip', slug: 'electronics', color: 'bg-blue-500' },
  { name: 'Fashion', icon: 'i-heroicons-sparkles', slug: 'fashion', color: 'bg-pink-500' },
  { name: 'Home & Garden', icon: 'i-heroicons-home-modern', slug: 'home-garden', color: 'bg-green-500' },
  { name: 'Sports', icon: 'i-heroicons-trophy', slug: 'sports', color: 'bg-orange-500' },
  { name: 'Books', icon: 'i-heroicons-book-open', slug: 'books', color: 'bg-purple-500' },
  { name: 'Art', icon: 'i-heroicons-paint-brush', slug: 'art', color: 'bg-rose-500' },
  { name: 'Food', icon: 'i-heroicons-cake', slug: 'food', color: 'bg-amber-500' },
  { name: 'Handmade', icon: 'i-heroicons-hand-raised', slug: 'handmade', color: 'bg-teal-500' },
]

const featuredProducts = ref([
  {
    id: '1',
    slug: 'wireless-noise-cancelling-headphones',
    name: 'Wireless Noise-Cancelling Headphones',
    price: 199.99,
    compareAtPrice: 249.99,
    rating: 4.5,
    reviewCount: 128,
    imageUrl: 'https://picsum.photos/seed/prod1/400/400',
    vendor: { name: 'AudioTech', slug: 'audiotech' },
  },
  {
    id: '2',
    slug: 'organic-cotton-tee',
    name: 'Organic Cotton Premium T-Shirt',
    price: 34.99,
    compareAtPrice: null,
    rating: 4.8,
    reviewCount: 89,
    imageUrl: 'https://picsum.photos/seed/prod2/400/400',
    vendor: { name: 'EcoWear', slug: 'ecowear' },
  },
  {
    id: '3',
    slug: 'smart-home-hub',
    name: 'Smart Home Hub Pro',
    price: 149.99,
    compareAtPrice: 199.99,
    rating: 4.2,
    reviewCount: 56,
    imageUrl: 'https://picsum.photos/seed/prod3/400/400',
    vendor: { name: 'SmartLiving', slug: 'smartliving' },
  },
  {
    id: '4',
    slug: 'handcrafted-leather-wallet',
    name: 'Handcrafted Leather Wallet',
    price: 59.99,
    compareAtPrice: null,
    rating: 4.9,
    reviewCount: 203,
    imageUrl: 'https://picsum.photos/seed/prod4/400/400',
    vendor: { name: 'CraftHouse', slug: 'crafthouse' },
  },
])

const howItWorks = [
  { title: 'Browse', description: 'Explore thousands of unique products from independent sellers.', icon: 'i-heroicons-magnifying-glass', step: 1 },
  { title: 'Purchase', description: 'Secure checkout with multiple payment options and buyer protection.', icon: 'i-heroicons-shopping-cart', step: 2 },
  { title: 'Receive', description: 'Fast shipping directly from the vendor to your door.', icon: 'i-heroicons-truck', step: 3 },
  { title: 'Review', description: 'Share your experience and help the community grow.', icon: 'i-heroicons-star', step: 4 },
]

onMounted(() => {
  isLoaded.value = true
})
</script>

<template>
  <div>
    <!-- Hero Section -->
    <section class="relative overflow-hidden min-h-[600px] flex items-center">
      <!-- Animated gradient background -->
      <div class="absolute inset-0 hero-gradient" />
      <div class="absolute inset-0 bg-[radial-gradient(ellipse_at_top_right,rgba(var(--color-primary-500),0.15),transparent_50%)]" />
      <div class="absolute inset-0 bg-[radial-gradient(ellipse_at_bottom_left,rgba(var(--color-primary-400),0.1),transparent_50%)]" />

      <!-- Floating shapes -->
      <div class="absolute inset-0 overflow-hidden pointer-events-none">
        <div class="absolute top-20 left-[10%] w-72 h-72 bg-primary/5 rounded-full blur-3xl floating-shape" />
        <div class="absolute bottom-20 right-[15%] w-96 h-96 bg-primary/5 rounded-full blur-3xl floating-shape-delayed" />
        <div class="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] bg-primary/3 rounded-full blur-3xl floating-shape-slow" />
      </div>

      <div class="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24 text-center">
        <div
          class="transition-all duration-1000 ease-out"
          :class="isLoaded ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-8'"
        >
          <UBadge variant="subtle" color="primary" class="mb-6 px-4 py-1.5 text-sm">
            Trusted by 10,000+ buyers
          </UBadge>
        </div>

        <h1
          class="text-5xl sm:text-6xl lg:text-7xl font-extrabold text-gray-900 dark:text-white mb-6 tracking-tight transition-all duration-1000 delay-100 ease-out"
          :class="isLoaded ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-8'"
        >
          Discover
          <span class="text-transparent bg-clip-text bg-gradient-to-r from-primary-500 to-primary-400">
            Unique Products
          </span>
          <br>
          from Indie Sellers
        </h1>

        <p
          class="text-xl text-gray-600 dark:text-gray-400 mb-10 max-w-2xl mx-auto transition-all duration-1000 delay-200 ease-out"
          :class="isLoaded ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-8'"
        >
          A curated marketplace connecting you with independent vendors offering handpicked,
          high-quality products you won't find anywhere else.
        </p>

        <div
          class="flex flex-col sm:flex-row items-center justify-center gap-4 transition-all duration-1000 delay-300 ease-out"
          :class="isLoaded ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-8'"
        >
          <UButton label="Start Shopping" to="/products" size="xl" icon="i-heroicons-arrow-right" trailing />
          <UButton label="Become a Seller" to="/account" size="xl" variant="outline" icon="i-heroicons-building-storefront" />
        </div>

        <!-- Stats -->
        <div
          class="mt-16 grid grid-cols-3 gap-8 max-w-lg mx-auto transition-all duration-1000 delay-500 ease-out"
          :class="isLoaded ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-8'"
        >
          <div>
            <div class="text-3xl font-bold text-gray-900 dark:text-white">5K+</div>
            <div class="text-sm text-gray-500">Products</div>
          </div>
          <div>
            <div class="text-3xl font-bold text-gray-900 dark:text-white">500+</div>
            <div class="text-sm text-gray-500">Vendors</div>
          </div>
          <div>
            <div class="text-3xl font-bold text-gray-900 dark:text-white">50K+</div>
            <div class="text-sm text-gray-500">Happy Customers</div>
          </div>
        </div>
      </div>
    </section>

    <!-- Categories Section -->
    <section class="py-20 bg-white dark:bg-gray-950">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="text-center mb-12">
          <h2 class="text-3xl font-bold text-gray-900 dark:text-white mb-3">Shop by Category</h2>
          <p class="text-gray-600 dark:text-gray-400">Find exactly what you're looking for</p>
        </div>

        <div class="grid grid-cols-2 sm:grid-cols-4 gap-4">
          <NuxtLink
            v-for="(cat, i) in categories"
            :key="cat.slug"
            :to="`/products?category=${cat.slug}`"
            class="group flex flex-col items-center gap-3 p-6 rounded-2xl bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-800 hover:border-primary/50 hover:shadow-lg hover:shadow-primary/5 transition-all duration-300 hover:-translate-y-1"
            :style="{ transitionDelay: `${i * 50}ms` }"
          >
            <div
              class="w-14 h-14 rounded-xl flex items-center justify-center text-white transition-transform duration-300 group-hover:scale-110"
              :class="cat.color"
            >
              <UIcon :name="cat.icon" class="w-7 h-7" />
            </div>
            <span class="text-sm font-semibold text-gray-900 dark:text-white">{{ cat.name }}</span>
          </NuxtLink>
        </div>
      </div>
    </section>

    <!-- Featured Products -->
    <section class="py-20 bg-gray-50 dark:bg-gray-900/50">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex items-center justify-between mb-10">
          <div>
            <h2 class="text-3xl font-bold text-gray-900 dark:text-white mb-2">Featured Products</h2>
            <p class="text-gray-600 dark:text-gray-400">Handpicked by our curators</p>
          </div>
          <UButton label="View All" to="/products" variant="outline" trailing-icon="i-heroicons-arrow-right" />
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          <div
            v-for="(product, i) in featuredProducts"
            :key="product.id"
            class="transition-all duration-700 ease-out"
            :class="isLoaded ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-8'"
            :style="{ transitionDelay: `${600 + i * 150}ms` }"
          >
            <ProductCard :product="product" />
          </div>
        </div>
      </div>
    </section>

    <!-- How it Works -->
    <section class="py-20 bg-white dark:bg-gray-950">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="text-center mb-16">
          <h2 class="text-3xl font-bold text-gray-900 dark:text-white mb-3">How It Works</h2>
          <p class="text-gray-600 dark:text-gray-400">Simple steps to find your perfect product</p>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-4 gap-8">
          <div
            v-for="(step, i) in howItWorks"
            :key="step.step"
            class="relative text-center group"
          >
            <!-- Connector line -->
            <div
              v-if="i < howItWorks.length - 1"
              class="hidden md:block absolute top-8 left-[60%] w-[80%] h-px bg-gradient-to-r from-primary/30 to-primary/10"
            />

            <div class="relative z-10 w-16 h-16 rounded-2xl bg-primary/10 dark:bg-primary/20 flex items-center justify-center mx-auto mb-4 transition-all duration-300 group-hover:bg-primary group-hover:scale-110">
              <UIcon
                :name="step.icon"
                class="w-8 h-8 text-primary transition-colors duration-300 group-hover:text-white"
              />
            </div>
            <div class="text-xs font-bold text-primary mb-2 uppercase tracking-widest">Step {{ step.step }}</div>
            <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">{{ step.title }}</h3>
            <p class="text-sm text-gray-600 dark:text-gray-400">{{ step.description }}</p>
          </div>
        </div>
      </div>
    </section>

    <!-- CTA Section -->
    <section class="py-20 bg-gradient-to-r from-primary-600 to-primary-500">
      <div class="max-w-4xl mx-auto px-4 text-center">
        <h2 class="text-3xl font-bold text-white mb-4">Ready to Start Selling?</h2>
        <p class="text-primary-100 text-lg mb-8">
          Join hundreds of vendors already growing their business on MarketHub.
        </p>
        <UButton label="Open Your Store" to="/account" size="xl" color="neutral" variant="solid" icon="i-heroicons-rocket-launch" />
      </div>
    </section>
  </div>
</template>

<style scoped>
.hero-gradient {
  background: linear-gradient(135deg, rgba(var(--color-primary-50), 0.5) 0%, transparent 50%, rgba(var(--color-primary-50), 0.3) 100%);
}
:root.dark .hero-gradient {
  background: linear-gradient(135deg, rgba(var(--color-primary-950), 0.5) 0%, transparent 50%, rgba(var(--color-primary-900), 0.3) 100%);
}

.floating-shape {
  animation: float 8s ease-in-out infinite;
}
.floating-shape-delayed {
  animation: float 10s ease-in-out 2s infinite;
}
.floating-shape-slow {
  animation: float 14s ease-in-out 1s infinite;
}

@keyframes float {
  0%, 100% { transform: translateY(0) scale(1); }
  50% { transform: translateY(-20px) scale(1.05); }
}
</style>
