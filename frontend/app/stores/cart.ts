import { defineStore } from 'pinia'
import { useAuthStore } from './auth'

export interface CartItem {
  productId: string
  productName: string
  productImage: string
  variantName: string
  price: number
  quantity: number
  stock: number
}

interface CartState {
  items: CartItem[]
  subtotal: number
  itemCount: number
  isOpen: boolean
  loading: boolean
  error: string | null
}

interface CartGqlResponse {
  items: Array<{
    productId: string
    productName: string
    productImage: string
    variantName: string
    price: number
    quantity: number
    stock: number
  }>
  subtotal: number
  itemCount: number
}

export const useCartStore = defineStore('cart', {
  state: (): CartState => ({
    items: [],
    subtotal: 0,
    itemCount: 0,
    isOpen: false,
    loading: false,
    error: null,
  }),

  actions: {
    _getGraphqlUrl(): string {
      const config = useRuntimeConfig()
      return config.public.graphqlUrl as string
    },

    _getAuthHeaders(): Record<string, string> {
      const auth = useAuthStore()
      if (auth.accessToken) {
        return { Authorization: `Bearer ${auth.accessToken}` }
      }
      return {}
    },

    async _execute<T>(query: string, variables?: Record<string, unknown>): Promise<T> {
      const { data, errors } = await $fetch<{
        data: T | null
        errors?: Array<{ message: string }>
      }>(this._getGraphqlUrl(), {
        method: 'POST',
        headers: this._getAuthHeaders(),
        body: { query, variables },
      })

      if (errors && errors.length > 0) {
        throw new Error(errors[0]!.message)
      }
      if (!data) {
        throw new Error('No data returned')
      }
      return data
    },

    _applyCart(cart: CartGqlResponse) {
      this.items = cart.items.map((item) => ({
        productId: item.productId,
        productName: item.productName,
        productImage: item.productImage,
        variantName: item.variantName,
        price: item.price,
        quantity: item.quantity,
        stock: item.stock,
      }))
      this.subtotal = cart.subtotal
      this.itemCount = cart.itemCount
    },

    toggleDrawer() {
      this.isOpen = !this.isOpen
    },

    openDrawer() {
      this.isOpen = true
    },

    closeDrawer() {
      this.isOpen = false
    },

    async fetchCart() {
      const auth = useAuthStore()
      if (!auth.isAuthenticated) {
        this.items = []
        this.subtotal = 0
        this.itemCount = 0
        return
      }

      this.loading = true
      this.error = null

      try {
        const data = await this._execute<{ cart: CartGqlResponse }>(`
          query Cart {
            cart {
              items {
                productId
                productName
                productImage
                variantName
                price
                quantity
                stock
              }
              subtotal
              itemCount
            }
          }
        `)
        this._applyCart(data.cart)
      } catch (err: any) {
        this.error = err.message || 'Failed to fetch cart'
      } finally {
        this.loading = false
      }
    },

    async addToCart(productId: string, quantity: number = 1, variantName: string = '') {
      this.loading = true
      this.error = null

      try {
        const data = await this._execute<{ addToCart: CartGqlResponse }>(
          `
            mutation AddToCart($productId: String!, $quantity: Int!, $variantName: String!) {
              addToCart(productId: $productId, quantity: $quantity, variantName: $variantName) {
                items {
                  productId
                  productName
                  productImage
                  variantName
                  price
                  quantity
                  stock
                }
                subtotal
                itemCount
              }
            }
          `,
          { productId, quantity, variantName },
        )
        this._applyCart(data.addToCart)
        this.openDrawer()
      } catch (err: any) {
        this.error = err.message || 'Failed to add item to cart'
        throw err
      } finally {
        this.loading = false
      }
    },

    async updateQuantity(productId: string, quantity: number, variantName: string = '') {
      this.loading = true
      this.error = null

      try {
        const data = await this._execute<{ updateCartQuantity: CartGqlResponse }>(
          `
            mutation UpdateCartQuantity($productId: String!, $quantity: Int!, $variantName: String!) {
              updateCartQuantity(productId: $productId, quantity: $quantity, variantName: $variantName) {
                items {
                  productId
                  productName
                  productImage
                  variantName
                  price
                  quantity
                  stock
                }
                subtotal
                itemCount
              }
            }
          `,
          { productId, quantity, variantName },
        )
        this._applyCart(data.updateCartQuantity)
      } catch (err: any) {
        this.error = err.message || 'Failed to update quantity'
        throw err
      } finally {
        this.loading = false
      }
    },

    async removeFromCart(productId: string, variantName: string = '') {
      this.loading = true
      this.error = null

      try {
        const data = await this._execute<{ removeFromCart: CartGqlResponse }>(
          `
            mutation RemoveFromCart($productId: String!, $variantName: String!) {
              removeFromCart(productId: $productId, variantName: $variantName) {
                items {
                  productId
                  productName
                  productImage
                  variantName
                  price
                  quantity
                  stock
                }
                subtotal
                itemCount
              }
            }
          `,
          { productId, variantName },
        )
        this._applyCart(data.removeFromCart)
      } catch (err: any) {
        this.error = err.message || 'Failed to remove item'
        throw err
      } finally {
        this.loading = false
      }
    },

    async clearCart() {
      this.loading = true
      this.error = null

      try {
        await this._execute<{ clearCart: boolean }>(`
          mutation ClearCart {
            clearCart
          }
        `)
        this.items = []
        this.subtotal = 0
        this.itemCount = 0
      } catch (err: any) {
        this.error = err.message || 'Failed to clear cart'
        throw err
      } finally {
        this.loading = false
      }
    },
  },
})
