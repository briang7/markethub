<script setup lang="ts">
import { useCartStore } from '~/stores/cart'

const cartStore = useCartStore()
const router = useRouter()

const currentStep = ref(1)
const isProcessing = ref(false)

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

// Payment form
const paymentForm = reactive({
  cardNumber: '',
  cardName: '',
  expiry: '',
  cvv: '',
  saveCard: false,
})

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
  // TODO: Replace with actual order mutation via villus
  // const { data } = await useMutation({
  //   query: CREATE_ORDER,
  //   variables: { input: { shipping: shippingForm, payment: paymentForm, items: cartStore.items } },
  // })
  await new Promise(resolve => setTimeout(resolve, 2000))
  cartStore.clearCart()
  isProcessing.value = false
  router.push('/account/orders')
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
    <div class="mb-12">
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

            <div class="p-4 rounded-xl bg-blue-50 dark:bg-blue-950/30 border border-blue-200 dark:border-blue-800 flex items-center gap-3">
              <UIcon name="i-heroicons-shield-check" class="w-5 h-5 text-blue-600 dark:text-blue-400 flex-shrink-0" />
              <p class="text-sm text-blue-700 dark:text-blue-300">
                Your payment information is encrypted and secure. We never store your full card number.
              </p>
            </div>

            <div>
              <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">Card Number</label>
              <UInput v-model="paymentForm.cardNumber" placeholder="1234 5678 9012 3456" icon="i-heroicons-credit-card" />
            </div>

            <div>
              <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">Name on Card</label>
              <UInput v-model="paymentForm.cardName" placeholder="John Doe" />
            </div>

            <div class="grid grid-cols-2 gap-4">
              <div>
                <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">Expiry Date</label>
                <UInput v-model="paymentForm.expiry" placeholder="MM/YY" />
              </div>
              <div>
                <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">CVV</label>
                <UInput v-model="paymentForm.cvv" type="password" placeholder="123" icon="i-heroicons-lock-closed" />
              </div>
            </div>

            <label class="flex items-center gap-2 text-sm text-gray-600 dark:text-gray-400 cursor-pointer">
              <input v-model="paymentForm.saveCard" type="checkbox" class="rounded border-gray-300 text-primary focus:ring-primary">
              Save card for future purchases
            </label>

            <!-- Stripe placeholder -->
            <div class="p-6 rounded-xl border-2 border-dashed border-gray-300 dark:border-gray-700 text-center">
              <UIcon name="i-heroicons-credit-card" class="w-8 h-8 text-gray-400 mx-auto mb-2" />
              <p class="text-sm text-gray-500">Stripe Elements integration will be embedded here</p>
            </div>

            <div class="flex justify-between pt-4">
              <UButton label="Back to Shipping" variant="outline" size="lg" icon="i-heroicons-arrow-left" @click="prevStep" />
              <UButton label="Review Order" size="lg" icon="i-heroicons-arrow-right" trailing @click="nextStep" />
            </div>
          </div>

          <!-- Step 3: Confirm -->
          <div v-else-if="currentStep === 3" key="confirm" class="space-y-6">
            <h2 class="text-xl font-semibold text-gray-900 dark:text-white">Review Your Order</h2>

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
                Card ending in {{ paymentForm.cardNumber.slice(-4) || '****' }}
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
        </Transition>
      </div>

      <!-- Order summary sidebar -->
      <div class="lg:col-span-1">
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
