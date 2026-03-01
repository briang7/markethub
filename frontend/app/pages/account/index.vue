<script setup lang="ts">
import { useAuthStore } from '~/stores/auth'

const authStore = useAuthStore()

const activeTab = ref('login')
const loginError = ref('')
const registerError = ref('')

// Login form
const loginForm = reactive({
  email: '',
  password: '',
  remember: false,
})

// Register form
const registerForm = reactive({
  name: '',
  email: '',
  password: '',
  confirmPassword: '',
  acceptTerms: false,
})

// Profile data computed from auth store (fallback for display)
const profile = computed(() => ({
  name: authStore.fullName || 'User',
  email: authStore.user?.email || '',
  phone: authStore.user?.phone || '',
  avatar: authStore.user?.avatar || 'https://picsum.photos/seed/user1/200/200',
  memberSince: '2025-06-15',
  ordersCount: 12,
  wishlistCount: 8,
  isSeller: authStore.isSeller,
}))

async function handleLogin() {
  loginError.value = ''
  try {
    await authStore.login(loginForm.email, loginForm.password)
  } catch (err: any) {
    loginError.value = err.message || 'Login failed'
  }
}

async function handleRegister() {
  registerError.value = ''
  if (registerForm.password !== registerForm.confirmPassword) {
    registerError.value = 'Passwords do not match'
    return
  }
  const [firstName, ...rest] = registerForm.name.split(' ')
  const lastName = rest.join(' ')
  try {
    await authStore.register(registerForm.email, registerForm.password, firstName || '', lastName)
  } catch (err: any) {
    registerError.value = err.message || 'Registration failed'
  }
}

function handleLogout() {
  authStore.logout()
}

function formatDate(d: string) {
  return new Date(d).toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric' })
}

const menuItems = [
  { label: 'Order History', to: '/account/orders', icon: 'i-heroicons-clipboard-document-list', description: 'View past orders and track shipments' },
  { label: 'Wishlist', to: '/account/wishlist', icon: 'i-heroicons-heart', description: 'Products you\'ve saved for later' },
  { label: 'Addresses', to: '/account/addresses', icon: 'i-heroicons-map-pin', description: 'Manage shipping addresses' },
  { label: 'Payment Methods', to: '/account/payments', icon: 'i-heroicons-credit-card', description: 'Manage payment methods' },
  { label: 'Notifications', to: '/account/notifications', icon: 'i-heroicons-bell', description: 'Notification preferences' },
  { label: 'Settings', to: '/account/settings', icon: 'i-heroicons-cog-6-tooth', description: 'Account settings and security' },
]
</script>

<template>
  <div class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
    <!-- Authenticated view -->
    <div v-if="authStore.isAuthenticated" class="space-y-8">
      <!-- Profile header -->
      <div class="flex items-start gap-6 p-6 rounded-2xl bg-gradient-to-r from-primary/5 to-primary/10 border border-primary/20">
        <img :src="profile.avatar" :alt="profile.name" class="w-20 h-20 rounded-2xl object-cover">
        <div class="flex-1">
          <h1 class="text-2xl font-bold text-gray-900 dark:text-white">{{ profile.name }}</h1>
          <p class="text-gray-500 flex items-center gap-1 mt-1">
            <UIcon name="i-heroicons-envelope" class="w-4 h-4" />
            {{ profile.email }}
          </p>
          <p class="text-sm text-gray-500 mt-1">
            Member since {{ formatDate(profile.memberSince) }}
          </p>
          <div class="flex items-center gap-4 mt-3">
            <UBadge variant="subtle">{{ profile.ordersCount }} Orders</UBadge>
            <UBadge variant="subtle" color="error">{{ profile.wishlistCount }} Wishlist</UBadge>
          </div>
        </div>
        <UButton icon="i-heroicons-pencil" variant="outline" label="Edit Profile" />
      </div>

      <!-- Stats -->
      <div class="grid grid-cols-3 gap-4">
        <div class="text-center p-4 rounded-xl bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-800">
          <div class="text-2xl font-bold text-gray-900 dark:text-white">{{ profile.ordersCount }}</div>
          <div class="text-sm text-gray-500">Orders</div>
        </div>
        <div class="text-center p-4 rounded-xl bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-800">
          <div class="text-2xl font-bold text-gray-900 dark:text-white">{{ profile.wishlistCount }}</div>
          <div class="text-sm text-gray-500">Wishlist</div>
        </div>
        <div class="text-center p-4 rounded-xl bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-800">
          <div class="text-2xl font-bold text-gray-900 dark:text-white">0</div>
          <div class="text-sm text-gray-500">Reviews</div>
        </div>
      </div>

      <!-- Menu grid -->
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <NuxtLink
          v-for="item in menuItems"
          :key="item.to"
          :to="item.to"
          class="group flex items-start gap-4 p-4 rounded-xl border border-gray-200 dark:border-gray-800 hover:border-primary/50 hover:shadow-md transition-all duration-200"
        >
          <div class="w-10 h-10 rounded-lg bg-primary/10 flex items-center justify-center flex-shrink-0 group-hover:bg-primary/20 transition-colors">
            <UIcon :name="item.icon" class="w-5 h-5 text-primary" />
          </div>
          <div>
            <h3 class="font-semibold text-gray-900 dark:text-white group-hover:text-primary transition-colors">{{ item.label }}</h3>
            <p class="text-sm text-gray-500 mt-0.5">{{ item.description }}</p>
          </div>
          <UIcon name="i-heroicons-chevron-right" class="w-4 h-4 text-gray-400 ml-auto self-center" />
        </NuxtLink>
      </div>

      <!-- Become a seller -->
      <div v-if="!profile.isSeller" class="rounded-2xl bg-gradient-to-r from-primary-600 to-primary-500 p-8 text-center">
        <UIcon name="i-heroicons-building-storefront" class="w-12 h-12 text-white/80 mx-auto mb-4" />
        <h3 class="text-xl font-bold text-white mb-2">Start Selling on MarketHub</h3>
        <p class="text-primary-100 mb-6 max-w-lg mx-auto">
          Turn your passion into profit. Set up your store in minutes and reach thousands of buyers.
        </p>
        <UButton label="Become a Seller" to="/seller" color="neutral" variant="solid" size="lg" icon="i-heroicons-rocket-launch" />
      </div>

      <!-- Logout -->
      <div class="text-center pt-4">
        <UButton label="Sign Out" variant="ghost" color="error" icon="i-heroicons-arrow-right-on-rectangle" @click="handleLogout" />
      </div>
    </div>

    <!-- Not authenticated: Login/Register -->
    <div v-else class="max-w-md mx-auto">
      <div class="text-center mb-8">
        <h1 class="text-3xl font-bold text-gray-900 dark:text-white mb-2">Welcome to MarketHub</h1>
        <p class="text-gray-500">Sign in or create an account to get started</p>
      </div>

      <div class="rounded-2xl border border-gray-200 dark:border-gray-800 overflow-hidden">
        <!-- Tab headers -->
        <div class="flex border-b border-gray-200 dark:border-gray-800">
          <button
            class="flex-1 py-3 text-sm font-semibold text-center transition-colors"
            :class="activeTab === 'login'
              ? 'text-primary border-b-2 border-primary bg-primary/5'
              : 'text-gray-500 hover:text-gray-700 dark:hover:text-gray-300'"
            @click="activeTab = 'login'"
          >
            Sign In
          </button>
          <button
            class="flex-1 py-3 text-sm font-semibold text-center transition-colors"
            :class="activeTab === 'register'
              ? 'text-primary border-b-2 border-primary bg-primary/5'
              : 'text-gray-500 hover:text-gray-700 dark:hover:text-gray-300'"
            @click="activeTab = 'register'"
          >
            Create Account
          </button>
        </div>

        <div class="p-6">
          <Transition
            mode="out-in"
            enter-active-class="transition-all duration-200 ease-out"
            enter-from-class="opacity-0 translate-y-2"
            enter-to-class="opacity-100 translate-y-0"
            leave-active-class="transition-all duration-150 ease-in"
            leave-from-class="opacity-100"
            leave-to-class="opacity-0"
          >
            <!-- Login form -->
            <form v-if="activeTab === 'login'" key="login" class="space-y-4" @submit.prevent="handleLogin">
              <div>
                <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">Email</label>
                <UInput v-model="loginForm.email" type="email" placeholder="you@example.com" icon="i-heroicons-envelope" />
              </div>
              <div>
                <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">Password</label>
                <UInput v-model="loginForm.password" type="password" placeholder="Enter your password" icon="i-heroicons-lock-closed" />
              </div>
              <div class="flex items-center justify-between">
                <label class="flex items-center gap-2 text-sm text-gray-600 dark:text-gray-400 cursor-pointer">
                  <input v-model="loginForm.remember" type="checkbox" class="rounded border-gray-300 text-primary focus:ring-primary">
                  Remember me
                </label>
                <button type="button" class="text-sm text-primary hover:underline">Forgot password?</button>
              </div>
              <UButton label="Sign In" type="submit" block size="lg" :loading="authStore.loading" />

              <div class="relative my-6">
                <div class="absolute inset-0 flex items-center">
                  <div class="w-full border-t border-gray-200 dark:border-gray-700" />
                </div>
                <div class="relative flex justify-center text-xs uppercase">
                  <span class="bg-white dark:bg-gray-900 px-2 text-gray-500">Or continue with</span>
                </div>
              </div>

              <div class="grid grid-cols-2 gap-3">
                <UButton label="Google" variant="outline" block icon="i-heroicons-globe-alt" />
                <UButton label="GitHub" variant="outline" block icon="i-heroicons-code-bracket" />
              </div>
            </form>

            <!-- Register form -->
            <form v-else key="register" class="space-y-4" @submit.prevent="handleRegister">
              <div>
                <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">Full Name</label>
                <UInput v-model="registerForm.name" placeholder="John Doe" icon="i-heroicons-user" />
              </div>
              <div>
                <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">Email</label>
                <UInput v-model="registerForm.email" type="email" placeholder="you@example.com" icon="i-heroicons-envelope" />
              </div>
              <div>
                <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">Password</label>
                <UInput v-model="registerForm.password" type="password" placeholder="Create a password" icon="i-heroicons-lock-closed" />
              </div>
              <div>
                <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">Confirm Password</label>
                <UInput v-model="registerForm.confirmPassword" type="password" placeholder="Confirm your password" icon="i-heroicons-lock-closed" />
              </div>
              <label class="flex items-start gap-2 text-sm text-gray-600 dark:text-gray-400 cursor-pointer">
                <input v-model="registerForm.acceptTerms" type="checkbox" class="mt-0.5 rounded border-gray-300 text-primary focus:ring-primary">
                <span>I agree to the <a href="#" class="text-primary hover:underline">Terms of Service</a> and <a href="#" class="text-primary hover:underline">Privacy Policy</a></span>
              </label>
              <UButton label="Create Account" type="submit" block size="lg" :loading="authStore.loading" />
            </form>
          </Transition>
        </div>
      </div>
    </div>
  </div>
</template>
