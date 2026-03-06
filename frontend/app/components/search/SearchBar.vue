<script setup lang="ts">
import { useDebounceFn, onClickOutside } from '@vueuse/core'
import { SEARCH_SUGGESTIONS_QUERY } from '~/graphql/queries'

const config = useRuntimeConfig()
const query = ref('')
const isExpanded = ref(false)
const showResults = ref(false)
const isSearching = ref(false)
const results = ref<Array<{ id: string; name: string; slug: string; imageUrl: string; price: number }>>([])
const recentSearches = ref<string[]>([])
const searchContainer = ref<HTMLElement>()
const searchInput = ref<HTMLInputElement>()

onClickOutside(searchContainer, () => {
  showResults.value = false
  if (!query.value) isExpanded.value = false
})

function expand() {
  isExpanded.value = true
  showResults.value = true
  nextTick(() => {
    searchInput.value?.focus()
  })
}

const debouncedSearch = useDebounceFn(async (term: string) => {
  if (term.length < 2) {
    results.value = []
    isSearching.value = false
    return
  }
  isSearching.value = true
  try {
    const res = await $fetch<any>(config.public.graphqlUrl as string, {
      method: 'POST',
      body: { query: SEARCH_SUGGESTIONS_QUERY, variables: { query: term, limit: 5 } },
    })
    if (res.data?.searchSuggestions) {
      results.value = res.data.searchSuggestions.map((s: any) => ({
        id: s.slug,
        name: s.name,
        slug: s.slug,
        imageUrl: s.image || `https://picsum.photos/seed/${s.slug}/100/100`,
        price: s.price,
      }))
    }
  } catch {
    results.value = []
  } finally {
    isSearching.value = false
  }
}, 300)

watch(query, (val) => {
  debouncedSearch(val)
})

function submitSearch() {
  if (!query.value.trim()) return
  const term = query.value.trim()
  recentSearches.value = [term, ...recentSearches.value.filter(s => s !== term)].slice(0, 5)
  navigateTo(`/products?q=${encodeURIComponent(term)}`)
  showResults.value = false
  isExpanded.value = false
}

function selectRecent(term: string) {
  query.value = term
  submitSearch()
}

function clearRecent() {
  recentSearches.value = []
}

function formatPrice(val: number) {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(val)
}
</script>

<template>
  <div ref="searchContainer" class="relative">
    <!-- Collapsed state: icon button -->
    <UButton
      v-if="!isExpanded"
      icon="i-heroicons-magnifying-glass"
      variant="ghost"
      aria-label="Search"
      @click="expand"
    />

    <!-- Expanded state: search input -->
    <Transition
      enter-active-class="transition-all duration-300 ease-out"
      enter-from-class="w-0 opacity-0"
      enter-to-class="w-72 opacity-100"
      leave-active-class="transition-all duration-200 ease-in"
      leave-from-class="w-72 opacity-100"
      leave-to-class="w-0 opacity-0"
    >
      <div v-if="isExpanded" class="w-72">
        <UInput
          ref="searchInput"
          v-model="query"
          placeholder="Search products..."
          icon="i-heroicons-magnifying-glass"
          size="sm"
          class="w-full"
          @focus="showResults = true"
          @keydown.enter="submitSearch"
          @keydown.escape="isExpanded = false; showResults = false"
        />
      </div>
    </Transition>

    <!-- Dropdown results -->
    <Transition
      enter-active-class="transition-all duration-200 ease-out"
      enter-from-class="opacity-0 -translate-y-2"
      enter-to-class="opacity-100 translate-y-0"
      leave-active-class="transition-all duration-150 ease-in"
      leave-from-class="opacity-100 translate-y-0"
      leave-to-class="opacity-0 -translate-y-2"
    >
      <div
        v-if="showResults && isExpanded"
        class="absolute top-full right-0 mt-2 w-80 bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 shadow-xl overflow-hidden z-50"
      >
        <!-- Loading -->
        <div v-if="isSearching" class="p-4 space-y-3">
          <div v-for="n in 3" :key="n" class="flex items-center gap-3">
            <USkeleton class="w-10 h-10 rounded-lg" />
            <div class="flex-1 space-y-1">
              <USkeleton class="h-3 w-3/4" />
              <USkeleton class="h-3 w-1/3" />
            </div>
          </div>
        </div>

        <!-- Results -->
        <div v-else-if="results.length > 0" class="max-h-64 overflow-y-auto">
          <NuxtLink
            v-for="result in results"
            :key="result.id"
            :to="`/products/${result.slug}`"
            class="flex items-center gap-3 px-4 py-3 hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors"
            @click="showResults = false; isExpanded = false"
          >
            <img :src="result.imageUrl" :alt="result.name" class="w-10 h-10 rounded-lg object-cover">
            <div class="flex-1 min-w-0">
              <p class="text-sm font-medium text-gray-900 dark:text-white truncate">{{ result.name }}</p>
              <p class="text-xs text-primary font-semibold">{{ formatPrice(result.price) }}</p>
            </div>
          </NuxtLink>
          <div class="border-t border-gray-200 dark:border-gray-800 p-2">
            <UButton
              :label="`View all results for &quot;${query}&quot;`"
              variant="ghost"
              block
              size="sm"
              @click="submitSearch"
            />
          </div>
        </div>

        <!-- No results -->
        <div v-else-if="query.length >= 2 && !isSearching" class="p-6 text-center">
          <UIcon name="i-heroicons-magnifying-glass" class="w-8 h-8 text-gray-400 mx-auto mb-2" />
          <p class="text-sm text-gray-500">No products found for "{{ query }}"</p>
        </div>

        <!-- Recent searches -->
        <div v-else-if="recentSearches.length > 0" class="p-2">
          <div class="flex items-center justify-between px-2 py-1">
            <span class="text-xs font-medium text-gray-500 uppercase tracking-wider">Recent</span>
            <button class="text-xs text-primary hover:underline" @click="clearRecent">Clear</button>
          </div>
          <button
            v-for="term in recentSearches"
            :key="term"
            class="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors text-left"
            @click="selectRecent(term)"
          >
            <UIcon name="i-heroicons-clock" class="w-4 h-4 text-gray-400" />
            {{ term }}
          </button>
        </div>

        <!-- Default prompt -->
        <div v-else class="p-6 text-center">
          <p class="text-sm text-gray-500">Start typing to search...</p>
        </div>
      </div>
    </Transition>
  </div>
</template>
