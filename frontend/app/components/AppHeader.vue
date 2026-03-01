<script setup lang="ts">
import { useCartStore } from '~/stores/cart'
import { useAuthStore } from '~/stores/auth'

const colorMode = useColorMode()
const cartStore = useCartStore()
const authStore = useAuthStore()

const links = [
  { label: 'Home', to: '/' },
  { label: 'Products', to: '/products' },
]
</script>

<template>
  <header class="border-b border-gray-200 dark:border-gray-800 bg-white/80 dark:bg-gray-950/80 backdrop-blur-lg sticky top-0 z-50">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex items-center justify-between h-16">
        <div class="flex items-center gap-8">
          <NuxtLink to="/" class="text-xl font-bold text-primary flex items-center gap-2">
            <div class="w-8 h-8 rounded-lg bg-primary flex items-center justify-center">
              <span class="text-white font-bold text-sm">M</span>
            </div>
            MarketHub
          </NuxtLink>
          <nav class="hidden md:flex items-center gap-1">
            <UButton
              v-for="link in links"
              :key="link.to"
              :to="link.to"
              variant="ghost"
              :label="link.label"
            />
          </nav>
        </div>

        <div class="flex items-center gap-2">
          <SearchBar />
          <div class="relative">
            <UButton
              icon="i-heroicons-shopping-cart"
              variant="ghost"
              aria-label="Cart"
              @click="cartStore.toggleDrawer()"
            />
            <Transition
              enter-active-class="transition-all duration-200 ease-out"
              enter-from-class="scale-0 opacity-0"
              enter-to-class="scale-100 opacity-100"
              leave-active-class="transition-all duration-150 ease-in"
              leave-from-class="scale-100 opacity-100"
              leave-to-class="scale-0 opacity-0"
            >
              <span
                v-if="cartStore.itemCount > 0"
                class="absolute -top-1 -right-1 min-w-[18px] h-[18px] rounded-full bg-primary text-white text-[10px] font-bold flex items-center justify-center px-1"
              >
                {{ cartStore.itemCount > 99 ? '99+' : cartStore.itemCount }}
              </span>
            </Transition>
          </div>
          <UButton
            :icon="colorMode.value === 'dark' ? 'i-heroicons-sun' : 'i-heroicons-moon'"
            variant="ghost"
            aria-label="Toggle dark mode"
            @click="colorMode.preference = colorMode.value === 'dark' ? 'light' : 'dark'"
          />
          <UButton
            icon="i-heroicons-user"
            variant="ghost"
            to="/account"
            aria-label="Account"
          />
          <UButton
            v-if="authStore.isSeller"
            icon="i-heroicons-building-storefront"
            variant="ghost"
            to="/seller"
            aria-label="Seller Dashboard"
          />
        </div>
      </div>
    </div>

    <!-- Cart Drawer -->
    <CartDrawer />
  </header>
</template>
