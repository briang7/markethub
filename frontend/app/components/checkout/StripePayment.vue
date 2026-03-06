<script setup lang="ts">
import { loadStripe, type Stripe, type StripeCardElement } from '@stripe/stripe-js'

const config = useRuntimeConfig()
const emit = defineEmits<{
  (e: 'ready'): void
  (e: 'error', message: string): void
  (e: 'payment-method', id: string, last4: string): void
}>()

const cardContainer = ref<HTMLElement>()
const isLoading = ref(true)
const cardError = ref('')
const cardComplete = ref(false)

let stripe: Stripe | null = null
let cardElement: StripeCardElement | null = null

async function initStripe() {
  const key = config.public.stripePublicKey as string || 'pk_test_placeholder'
  stripe = await loadStripe(key)

  if (!stripe) {
    cardError.value = 'Failed to load Stripe. Please refresh the page.'
    isLoading.value = false
    return
  }

  const elements = stripe.elements({
    fonts: [{ cssSrc: 'https://fonts.googleapis.com/css2?family=Inter:wght@400;500&display=swap' }],
  })

  cardElement = elements.create('card', {
    style: {
      base: {
        fontSize: '16px',
        fontFamily: '"Inter", system-ui, sans-serif',
        fontSmoothing: 'antialiased',
        color: '#1f2937',
        '::placeholder': { color: '#9ca3af' },
        iconColor: '#6366f1',
      },
      invalid: {
        color: '#ef4444',
        iconColor: '#ef4444',
      },
    },
    hidePostalCode: true,
  })

  if (cardContainer.value) {
    cardElement.mount(cardContainer.value)
  }

  cardElement.on('ready', () => {
    isLoading.value = false
    emit('ready')
  })

  cardElement.on('change', (event) => {
    cardComplete.value = event.complete
    cardError.value = event.error?.message || ''
  })
}

async function createPaymentMethod(): Promise<{ id: string; last4: string } | null> {
  if (!stripe || !cardElement) {
    cardError.value = 'Stripe not initialized'
    return null
  }

  const { paymentMethod, error } = await stripe.createPaymentMethod({
    type: 'card',
    card: cardElement,
  })

  if (error) {
    cardError.value = error.message || 'Payment failed'
    emit('error', cardError.value)
    return null
  }

  const last4 = paymentMethod.card?.last4 || '****'
  emit('payment-method', paymentMethod.id, last4)
  return { id: paymentMethod.id, last4 }
}

defineExpose({ createPaymentMethod, cardComplete })

onMounted(() => {
  initStripe()
})

onBeforeUnmount(() => {
  cardElement?.destroy()
})
</script>

<template>
  <div class="space-y-4">
    <!-- Security banner -->
    <div class="p-4 rounded-xl bg-blue-50 dark:bg-blue-950/30 border border-blue-200 dark:border-blue-800 flex items-center gap-3">
      <UIcon name="i-heroicons-shield-check" class="w-5 h-5 text-blue-600 dark:text-blue-400 flex-shrink-0" />
      <p class="text-sm text-blue-700 dark:text-blue-300">
        Your payment is processed securely by Stripe. We never store your card details.
      </p>
    </div>

    <!-- Card Element container -->
    <div>
      <label class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1.5 block">Card Details</label>
      <div class="relative">
        <!-- Loading skeleton -->
        <div v-if="isLoading" class="h-12 rounded-lg border border-gray-300 dark:border-gray-600 bg-gray-50 dark:bg-gray-800 flex items-center justify-center">
          <div class="flex items-center gap-2 text-sm text-gray-400">
            <UIcon name="i-heroicons-arrow-path" class="w-4 h-4 animate-spin" />
            Loading payment form...
          </div>
        </div>
        <!-- Stripe Card Element mounts here -->
        <div
          ref="cardContainer"
          class="p-3.5 rounded-lg border transition-colors duration-200"
          :class="[
            cardError
              ? 'border-red-400 dark:border-red-600 bg-red-50/50 dark:bg-red-950/20'
              : cardComplete
                ? 'border-green-400 dark:border-green-600 bg-green-50/50 dark:bg-green-950/20'
                : 'border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-900',
            isLoading && 'opacity-0 absolute inset-0',
          ]"
        />
      </div>
      <!-- Error message -->
      <Transition
        enter-active-class="transition-all duration-200 ease-out"
        enter-from-class="opacity-0 -translate-y-1"
        enter-to-class="opacity-100 translate-y-0"
        leave-active-class="transition-all duration-150 ease-in"
      >
        <p v-if="cardError" class="mt-1.5 text-sm text-red-600 dark:text-red-400 flex items-center gap-1">
          <UIcon name="i-heroicons-exclamation-circle" class="w-4 h-4" />
          {{ cardError }}
        </p>
      </Transition>
      <!-- Complete indicator -->
      <Transition
        enter-active-class="transition-all duration-200 ease-out"
        enter-from-class="opacity-0 -translate-y-1"
        enter-to-class="opacity-100 translate-y-0"
        leave-active-class="transition-all duration-150 ease-in"
      >
        <p v-if="cardComplete && !cardError" class="mt-1.5 text-sm text-green-600 dark:text-green-400 flex items-center gap-1">
          <UIcon name="i-heroicons-check-circle" class="w-4 h-4" />
          Card details complete
        </p>
      </Transition>
    </div>

    <!-- Accepted cards -->
    <div class="flex items-center gap-2 text-xs text-gray-400">
      <span>Accepted:</span>
      <div class="flex gap-1.5">
        <span class="px-1.5 py-0.5 rounded bg-gray-100 dark:bg-gray-800 font-medium">Visa</span>
        <span class="px-1.5 py-0.5 rounded bg-gray-100 dark:bg-gray-800 font-medium">Mastercard</span>
        <span class="px-1.5 py-0.5 rounded bg-gray-100 dark:bg-gray-800 font-medium">Amex</span>
        <span class="px-1.5 py-0.5 rounded bg-gray-100 dark:bg-gray-800 font-medium">Discover</span>
      </div>
    </div>
  </div>
</template>
