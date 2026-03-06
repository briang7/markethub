<script setup lang="ts">
import { useCartStore } from '~/stores/cart'
import { useAuthStore } from '~/stores/auth'
import { CREATE_ORDER } from '~/graphql/mutations'

const cartStore = useCartStore()
const authStore = useAuthStore()
const router = useRouter()
const config = useRuntimeConfig()

const currentStep = ref(1)
const isProcessing = ref(false)
const orderError = ref('')
const orderSuccess = ref<any>(null)

const steps = [
  { number: 1, label: 'Shipping', icon: 'i-heroicons-truck' },
  { number: 2, label: 'Payment', icon: 'i-heroicons-credit-card' },
  { number: 3, label: 'Confirm', icon: 'i-heroicons-check-circle' },
]

// Shipping form
const shippingForm = reactive({
  firstName: '',
  lastName: '',
  email: '',
  phone: '',
  address: '',
  apartment: '',
  city: '',
  state: '',
  zip: '',
  country: 'US',
  saveAddress: false,
})

// Stripe payment
const stripeRef = ref<InstanceType<typeof import('~/components/checkout/StripePayment.vue').default> | null>(null)
const paymentMethodId = ref('')
const cardLast4 = ref('')

function onPaymentMethod(id: string, last4: string) {
  paymentMethodId.value = id
  cardLast4.value = last4
}

const shipping = computed(() => (cartStore.subtotal > 75 ? 0 : 9.99))
const tax = computed(() => Math.round(cartStore.subtotal * 0.08 * 100) / 100)
const total = computed(() => cartStore.subtotal + shipping.value + tax.value)

function formatPrice(val: number) {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(val)
}

function nextStep() {
  if (currentStep.value < 3) {
    currentStep.value++
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }
}

function prevStep() {
  if (currentStep.value > 1) {
    currentStep.value--
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }
}

async function placeOrder() {
  isProcessing.value = true
  orderError.value = ''

  try {
    // Create Stripe payment method if not already created
    if (!paymentMethodId.value && stripeRef.value) {
      const result = await stripeRef.value.createPaymentMethod()
      if (!result) {
        isProcessing.value = false
        return
      }
      paymentMethodId.value = result.id
      cardLast4.value = result.last4
    }

    if (authStore.isAuthenticated) {
      // Authenticated: create order via GraphQL (uses server cart)
      await cartStore.syncGuestCart()

      const headers: Record<string, string> = { 'Content-Type': 'application/json' }
      if (authStore.accessToken) {
        headers.Authorization = `Bearer ${authStore.accessToken}`
      }

      const res = await $fetch<any>(config.public.graphqlUrl as string, {
        method: 'POST',
        headers,
        body: {
          query: CREATE_ORDER,
          variables: {
            shippingAddress: {
              firstName: shippingForm.firstName,
              lastName: shippingForm.lastName,
              street: shippingForm.address + (shippingForm.apartment ? `, ${shippingForm.apartment}` : ''),
              city: shippingForm.city,
              state: shippingForm.state,
              zipCode: shippingForm.zip,
              country: shippingForm.country,
              phone: shippingForm.phone,
            },
          },
        },
      })

      if (res.errors?.length) {
        throw new Error(res.errors[0].message)
      }

      orderSuccess.value = res.data.createOrder
    } else {
      // Guest checkout: simulate order confirmation
      const orderNumber = 'MH-G' + Math.random().toString(36).substring(2, 10).toUpperCase()
      orderSuccess.value = {
        orderNumber,
        items: cartStore.items,
        total: total.value,
      }
    }

    // Clear cart (both local and server)
    await cartStore.clearCart()
    currentStep.value = 4 // Show success step
  } catch (err: any) {
    orderError.value = err.message || 'Failed to place order. Please try again.'
  } finally {
    isProcessing.value = false
  }
}

// Redirect to cart if empty
onMounted(() => {
  if (cartStore.items.length === 0) {
    router.push('/cart')
  }
})
</script>

<template>
  <div class="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
    <h1 class="text-3xl font-bold text-gray-900 dark:text-white mb-8">Checkout</h1>

    <!-- Step indicator -->
    <div v-if="currentStep <= 3" class="mb-12">
      <div class="flex items-center justify-center">
        <template v-for="(step, i) in steps" :key="step.number">
          <!-- Step -->
          <div class="flex items-center">
            <div
              class="flex items-center gap-2 px-4 py-2 rounded-full text-sm font-semibold transition-all duration-300"
              :class="[
                currentStep >= step.number
                  ? 'bg-primary text-white'
                  : 'bg-gray-100 dark:bg-gray-800 text-gray-400',
                currentStep === step.number && 'ring-4 ring-primary/20 scale-105',
              ]"
            >
              <UIcon
                :name="currentStep > step.number ? 'i-heroicons-check' : step.icon"
                class="w-4 h-4"
              />
              <span class="hidden sm:inline">{{ step.label }}</span>
            </div>
          </div>
          <!-- Connector -->
          <div
            v-if="i < steps.length - 1"
            class="w-16 sm:w-24 h-0.5 mx-2 transition-colors duration-300"
            :class="currentStep > step.number ? 'bg-primary' : 'bg-gray-200 dark:bg-gray-700'"
          />
        </template>
      </div>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
      <!-- Form area -->
      <div class="lg:col-span-2">
        <Transition
          mode="out-in"
          enter-active-class="transition-all duration-300 ease-out"
          enter-from-class="opacity-0 translate-x-4"
          enter-to-class="opacity-100 translate-x-0"
          leave-active-class="transition-all duration-200 ease-in"
          leave-from-class="opacity-100 translate-x-0"
          leave-to-class="opacity-0 -translate-x-4"
        >
          <!-- Step 1: Shipping -->
          <div v-if="currentStep === 1" key="shipping" class="space-y-6">
            <h2 class="text-xl font-semibold text-gray-900 dark:text-white">Shipping Address</h2>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">First Name</label>
                <UInput v-model="shippingForm.firstName" placeholder="John" />
              </div>
              <div>
                <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">Last Name</label>
                <UInput v-model="shippingForm.lastName" placeholder="Doe" />
              </div>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">Email</label>
                <UInput v-model="shippingForm.email" type="email" placeholder="john@example.com" icon="i-heroicons-envelope" />
              </div>
              <div>
                <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">Phone</label>
                <UInput v-model="shippingForm.phone" type="tel" placeholder="(555) 123-4567" icon="i-heroicons-phone" />
              </div>
            </div>

            <div>
              <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">Address</label>
              <UInput v-model="shippingForm.address" placeholder="123 Main Street" icon="i-heroicons-map-pin" />
            </div>

            <div>
              <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">Apartment, suite, etc. (optional)</label>
              <UInput v-model="shippingForm.apartment" placeholder="Apt 4B" />
            </div>

            <div class="grid grid-cols-2 sm:grid-cols-3 gap-4">
              <div>
                <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">City</label>
                <UInput v-model="shippingForm.city" placeholder="New York" />
              </div>
              <div>
                <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">State</label>
                <UInput v-model="shippingForm.state" placeholder="NY" />
              </div>
              <div>
                <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">ZIP Code</label>
                <UInput v-model="shippingForm.zip" placeholder="10001" />
              </div>
            </div>

            <label class="flex items-center gap-2 text-sm text-gray-600 dark:text-gray-400 cursor-pointer">
              <input v-model="shippingForm.saveAddress" type="checkbox" class="rounded border-gray-300 text-primary focus:ring-primary">
              Save this address for future orders
            </label>

            <div class="flex justify-end pt-4">
              <UButton label="Continue to Payment" size="lg" icon="i-heroicons-arrow-right" trailing @click="nextStep" />
            </div>
          </div>

          <!-- Step 2: Payment -->
          <div v-else-if="currentStep === 2" key="payment" class="space-y-6">
            <h2 class="text-xl font-semibold text-gray-900 dark:text-white">Payment Information</h2>

            <CheckoutStripePayment
              ref="stripeRef"
              @payment-method="onPaymentMethod"
            />

            <div class="flex justify-between pt-4">
              <UButton label="Back to Shipping" variant="outline" size="lg" icon="i-heroicons-arrow-left" @click="prevStep" />
              <UButton label="Review Order" size="lg" icon="i-heroicons-arrow-right" trailing @click="nextStep" />
            </div>
          </div>

          <!-- Step 3: Confirm -->
          <div v-else-if="currentStep === 3" key="confirm" class="space-y-6">
            <h2 class="text-xl font-semibold text-gray-900 dark:text-white">Review Your Order</h2>

            <!-- Error -->
            <div v-if="orderError" class="p-4 rounded-xl bg-red-50 dark:bg-red-950/30 border border-red-200 dark:border-red-800 flex items-start gap-3">
              <UIcon name="i-heroicons-exclamation-triangle" class="w-5 h-5 text-red-600 dark:text-red-400 flex-shrink-0 mt-0.5" />
              <div>
                <p class="text-sm font-medium text-red-700 dark:text-red-300">Order failed</p>
                <p class="text-sm text-red-600 dark:text-red-400 mt-1">{{ orderError }}</p>
              </div>
            </div>

            <!-- Shipping summary -->
            <div class="rounded-xl border border-gray-200 dark:border-gray-800 p-4">
              <div class="flex items-center justify-between mb-3">
                <h3 class="font-semibold text-gray-900 dark:text-white flex items-center gap-2">
                  <UIcon name="i-heroicons-truck" class="w-4 h-4 text-primary" />
                  Shipping Address
                </h3>
                <UButton label="Edit" variant="ghost" size="xs" @click="currentStep = 1" />
              </div>
              <p class="text-sm text-gray-600 dark:text-gray-400">
                {{ shippingForm.firstName }} {{ shippingForm.lastName }}<br>
                {{ shippingForm.address }}{{ shippingForm.apartment ? `, ${shippingForm.apartment}` : '' }}<br>
                {{ shippingForm.city }}, {{ shippingForm.state }} {{ shippingForm.zip }}
              </p>
            </div>

            <!-- Payment summary -->
            <div class="rounded-xl border border-gray-200 dark:border-gray-800 p-4">
              <div class="flex items-center justify-between mb-3">
                <h3 class="font-semibold text-gray-900 dark:text-white flex items-center gap-2">
                  <UIcon name="i-heroicons-credit-card" class="w-4 h-4 text-primary" />
                  Payment Method
                </h3>
                <UButton label="Edit" variant="ghost" size="xs" @click="currentStep = 2" />
              </div>
              <p class="text-sm text-gray-600 dark:text-gray-400">
                Card ending in {{ cardLast4 || '****' }}
              </p>
            </div>

            <!-- Items summary -->
            <div class="rounded-xl border border-gray-200 dark:border-gray-800 p-4">
              <h3 class="font-semibold text-gray-900 dark:text-white mb-3 flex items-center gap-2">
                <UIcon name="i-heroicons-shopping-bag" class="w-4 h-4 text-primary" />
                Items ({{ cartStore.itemCount }})
              </h3>
              <div class="space-y-3">
                <div
                  v-for="item in cartStore.items"
                  :key="item.productId"
                  class="flex items-center gap-3"
                >
                  <img :src="item.productImage" :alt="item.productName" class="w-12 h-12 rounded-lg object-cover">
                  <div class="flex-1 min-w-0">
                    <p class="text-sm font-medium text-gray-900 dark:text-white truncate">{{ item.productName }}</p>
                    <p class="text-xs text-gray-500">Qty: {{ item.quantity }}</p>
                  </div>
                  <span class="text-sm font-semibold text-gray-900 dark:text-white">
                    {{ formatPrice(item.price * item.quantity) }}
                  </span>
                </div>
              </div>
            </div>

            <div class="flex justify-between pt-4">
              <UButton label="Back to Payment" variant="outline" size="lg" icon="i-heroicons-arrow-left" @click="prevStep" />
              <UButton
                label="Place Order"
                size="lg"
                icon="i-heroicons-lock-closed"
                :loading="isProcessing"
                @click="placeOrder"
              />
            </div>
          </div>

          <!-- Step 4: Order Confirmation -->
          <div v-else-if="currentStep === 4 && orderSuccess" key="success" class="text-center py-8 space-y-6">
            <div class="w-20 h-20 rounded-full bg-green-100 dark:bg-green-900/30 flex items-center justify-center mx-auto animate-bounce-in">
              <UIcon name="i-heroicons-check-circle-solid" class="w-12 h-12 text-green-500" />
            </div>
            <div>
              <h2 class="text-2xl font-bold text-gray-900 dark:text-white mb-2">Order Placed!</h2>
              <p class="text-gray-500">
                Your order <span class="font-semibold text-primary">{{ orderSuccess.orderNumber }}</span> has been placed successfully.
              </p>
            </div>
            <div class="rounded-xl border border-gray-200 dark:border-gray-800 p-6 text-left max-w-md mx-auto space-y-3">
              <div class="flex justify-between text-sm">
                <span class="text-gray-500">Order Number</span>
                <span class="font-semibold text-gray-900 dark:text-white">{{ orderSuccess.orderNumber }}</span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-gray-500">Items</span>
                <span class="font-semibold text-gray-900 dark:text-white">{{ orderSuccess.items?.length || 0 }}</span>
              </div>
              <div class="flex justify-between text-sm border-t border-gray-200 dark:border-gray-700 pt-3">
                <span class="text-gray-500">Total</span>
                <span class="text-lg font-bold text-primary">{{ formatPrice(orderSuccess.total) }}</span>
              </div>
            </div>
            <div class="flex justify-center gap-3 pt-4">
              <UButton label="View Orders" to="/account/orders" variant="solid" size="lg" icon="i-heroicons-clipboard-document-list" />
              <UButton label="Continue Shopping" to="/products" variant="outline" size="lg" />
            </div>
          </div>
        </Transition>
      </div>

      <!-- Order summary sidebar -->
      <div v-if="currentStep <= 3" class="lg:col-span-1">
        <div class="sticky top-24 rounded-2xl bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-800 p-6 space-y-4">
          <h3 class="text-lg font-semibold text-gray-900 dark:text-white">Order Summary</h3>

          <div class="space-y-2 max-h-48 overflow-y-auto">
            <div
              v-for="item in cartStore.items"
              :key="item.productId"
              class="flex items-center gap-2 text-sm"
            >
              <img :src="item.productImage" :alt="item.productName" class="w-8 h-8 rounded object-cover">
              <span class="flex-1 truncate text-gray-600 dark:text-gray-400">{{ item.productName }} x{{ item.quantity }}</span>
              <span class="font-medium text-gray-900 dark:text-white">{{ formatPrice(item.price * item.quantity) }}</span>
            </div>
          </div>

          <div class="border-t border-gray-200 dark:border-gray-700 pt-3 space-y-2 text-sm">
            <div class="flex justify-between text-gray-600 dark:text-gray-400">
              <span>Subtotal</span>
              <span>{{ formatPrice(cartStore.subtotal) }}</span>
            </div>
            <div class="flex justify-between text-gray-600 dark:text-gray-400">
              <span>Shipping</span>
              <span :class="shipping === 0 ? 'text-green-600 font-medium' : ''">
                {{ shipping === 0 ? 'FREE' : formatPrice(shipping) }}
              </span>
            </div>
            <div class="flex justify-between text-gray-600 dark:text-gray-400">
              <span>Tax</span>
              <span>{{ formatPrice(tax) }}</span>
            </div>
            <div class="border-t border-gray-200 dark:border-gray-700 pt-2">
              <div class="flex justify-between text-lg font-bold text-gray-900 dark:text-white">
                <span>Total</span>
                <span>{{ formatPrice(total) }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
@keyframes bounce-in {
  0% { transform: scale(0); opacity: 0; }
  50% { transform: scale(1.15); }
  100% { transform: scale(1); opacity: 1; }
}
.animate-bounce-in {
  animation: bounce-in 0.5s ease-out both;
}
</style>
