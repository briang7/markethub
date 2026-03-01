<script setup lang="ts">
const route = useRoute()

const navLinks = [
  { label: 'Dashboard', to: '/seller', icon: 'i-heroicons-chart-bar-square' },
  { label: 'Products', to: '/seller/products', icon: 'i-heroicons-cube' },
  { label: 'Orders', to: '/seller/orders', icon: 'i-heroicons-clipboard-document-list' },
  { label: 'Analytics', to: '/seller/analytics', icon: 'i-heroicons-chart-pie' },
  { label: 'Settings', to: '/seller/settings', icon: 'i-heroicons-cog-6-tooth' },
]

const isSidebarCollapsed = ref(false)

function isActive(to: string) {
  if (to === '/seller') return route.path === '/seller'
  return route.path.startsWith(to)
}
</script>

<template>
  <div class="min-h-screen flex bg-gray-50 dark:bg-gray-950">
    <!-- Sidebar -->
    <aside
      class="sticky top-0 h-screen border-r border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-900 transition-all duration-300 flex flex-col"
      :class="isSidebarCollapsed ? 'w-16' : 'w-64'"
    >
      <!-- Logo -->
      <div class="h-16 flex items-center px-4 border-b border-gray-200 dark:border-gray-800">
        <NuxtLink to="/" class="flex items-center gap-2 overflow-hidden">
          <div class="w-8 h-8 rounded-lg bg-primary flex items-center justify-center flex-shrink-0">
            <span class="text-white font-bold text-sm">M</span>
          </div>
          <Transition
            enter-active-class="transition-all duration-200"
            enter-from-class="opacity-0 -translate-x-2"
            enter-to-class="opacity-100 translate-x-0"
          >
            <span v-if="!isSidebarCollapsed" class="text-lg font-bold text-gray-900 dark:text-white whitespace-nowrap">
              Seller Hub
            </span>
          </Transition>
        </NuxtLink>
      </div>

      <!-- Nav -->
      <nav class="flex-1 py-4 px-2 space-y-1 overflow-y-auto">
        <NuxtLink
          v-for="link in navLinks"
          :key="link.to"
          :to="link.to"
          class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all duration-200"
          :class="[
            isActive(link.to)
              ? 'bg-primary/10 text-primary dark:text-primary'
              : 'text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800 hover:text-gray-900 dark:hover:text-white',
          ]"
        >
          <UIcon :name="link.icon" class="w-5 h-5 flex-shrink-0" />
          <span v-if="!isSidebarCollapsed" class="whitespace-nowrap">{{ link.label }}</span>
        </NuxtLink>
      </nav>

      <!-- Collapse toggle -->
      <div class="p-2 border-t border-gray-200 dark:border-gray-800">
        <button
          class="w-full flex items-center justify-center p-2 rounded-lg text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors"
          @click="isSidebarCollapsed = !isSidebarCollapsed"
        >
          <UIcon
            :name="isSidebarCollapsed ? 'i-heroicons-chevron-right' : 'i-heroicons-chevron-left'"
            class="w-5 h-5 transition-transform"
          />
        </button>
      </div>
    </aside>

    <!-- Main content -->
    <div class="flex-1 flex flex-col min-w-0">
      <!-- Top bar -->
      <header class="h-16 border-b border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-900 flex items-center px-6 sticky top-0 z-40">
        <div class="flex-1" />
        <div class="flex items-center gap-3">
          <UButton icon="i-heroicons-bell" variant="ghost" aria-label="Notifications" />
          <UButton icon="i-heroicons-arrow-top-right-on-square" variant="ghost" label="View Store" to="/" />
          <UAvatar text="BS" size="sm" />
        </div>
      </header>

      <!-- Page content -->
      <main class="flex-1 p-6">
        <slot />
      </main>
    </div>
  </div>
</template>
