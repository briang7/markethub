<template>
  <footer class="border-t border-gray-200 dark:border-gray-800 py-8 mt-12">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex flex-col sm:flex-row items-center justify-between gap-4 text-sm text-gray-500">
        <p>&copy; {{ new Date().getFullYear() }} MarketHub. All rights reserved.</p>
        <div class="flex items-center gap-4">
          <NuxtLink to="/" class="hover:text-primary transition-colors">Home</NuxtLink>
          <NuxtLink to="/products" class="hover:text-primary transition-colors">Products</NuxtLink>
        </div>
      </div>
    </div>
  </footer>
</template>
