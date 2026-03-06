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

const CART_STORAGE_KEY = 'mh_guest_cart'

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

    _isAuthenticated(): boolean {
      const auth = useAuthStore()
      return auth.isAuthenticated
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

    _recalculate() {
      this.subtotal = this.items.reduce((sum, item) => sum + item.price * item.quantity, 0)
      this.itemCount = this.items.reduce((sum, item) => sum + item.quantity, 0)
    },

    _saveLocal() {
      if (import.meta.client) {
        localStorage.setItem(CART_STORAGE_KEY, JSON.stringify(this.items))
      }
    },

    _loadLocal() {
      if (import.meta.client) {
        try {
          const stored = localStorage.getItem(CART_STORAGE_KEY)
          if (stored) {
            this.items = JSON.parse(stored)
            this._recalculate()
          }
        } catch {
          // Corrupt data, ignore
        }
      }
    },

    _clearLocal() {
      if (import.meta.client) {
        localStorage.removeItem(CART_STORAGE_KEY)
      }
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
      if (this._isAuthenticated()) {
        // Authenticated: fetch from server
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
      } else {
        // Guest: load from localStorage
        this._loadLocal()
      }
    },

    async addToCart(productId: string, quantity: number = 1, variantName: string = '', productInfo?: { name: string; image: string; price: number; stock: number }) {
      this.loading = true
      this.error = null

      if (this._isAuthenticated()) {
        // Authenticated: use server cart
        try {
          const data = await this._execute<{ addToCart: CartGqlResponse }>(
            `
              mutation AddToCart($productId: PyObjectId!, $quantity: Int!, $variantName: String!) {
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
      } else {
        // Guest: use localStorage
        const key = `${productId}:${variantName}`
        const existing = this.items.find(
          (i) => i.productId === productId && i.variantName === variantName,
        )
        if (existing) {
          existing.quantity += quantity
        } else {
          this.items.push({
            productId,
            productName: productInfo?.name || 'Product',
            productImage: productInfo?.image || '',
            variantName,
            price: productInfo?.price || 0,
            quantity,
            stock: productInfo?.stock || 99,
          })
        }
        this._recalculate()
        this._saveLocal()
        this.openDrawer()
        this.loading = false
      }
    },

    async updateQuantity(productId: string, quantity: number, variantName: string = '') {
      this.loading = true
      this.error = null

      if (this._isAuthenticated()) {
        try {
          const data = await this._execute<{ updateCartQuantity: CartGqlResponse }>(
            `
              mutation UpdateCartQuantity($productId: PyObjectId!, $quantity: Int!, $variantName: String!) {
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
      } else {
        const item = this.items.find(
          (i) => i.productId === productId && i.variantName === variantName,
        )
        if (item) {
          if (quantity <= 0) {
            this.items = this.items.filter((i) => !(i.productId === productId && i.variantName === variantName))
          } else {
            item.quantity = quantity
          }
          this._recalculate()
          this._saveLocal()
        }
        this.loading = false
      }
    },

    async removeFromCart(productId: string, variantName: string = '') {
      this.loading = true
      this.error = null

      if (this._isAuthenticated()) {
        try {
          const data = await this._execute<{ removeFromCart: CartGqlResponse }>(
            `
              mutation RemoveFromCart($productId: PyObjectId!, $variantName: String!) {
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
      } else {
        this.items = this.items.filter(
          (i) => !(i.productId === productId && i.variantName === variantName),
        )
        this._recalculate()
        this._saveLocal()
        this.loading = false
      }
    },

    async clearCart() {
      this.loading = true
      this.error = null

      if (this._isAuthenticated()) {
        try {
          await this._execute<{ clearCart: boolean }>(`
            mutation ClearCart {
              clearCart
            }
          `)
        } catch (err: any) {
          this.error = err.message || 'Failed to clear cart'
          throw err
        } finally {
          this.loading = false
        }
      }

      this.items = []
      this.subtotal = 0
      this.itemCount = 0
      this._clearLocal()
      this.loading = false
    },

    /** Sync guest cart to server after login */
    async syncGuestCart() {
      if (!this._isAuthenticated()) return

      // Load any guest items from localStorage
      let guestItems: CartItem[] = []
      if (import.meta.client) {
        try {
          const stored = localStorage.getItem(CART_STORAGE_KEY)
          if (stored) {
            guestItems = JSON.parse(stored)
          }
        } catch { /* ignore */ }
      }

      if (guestItems.length === 0) return

      // Add each guest item to the server cart
      for (const item of guestItems) {
        try {
          await this._execute<{ addToCart: CartGqlResponse }>(
            `
              mutation AddToCart($productId: PyObjectId!, $quantity: Int!, $variantName: String!) {
                addToCart(productId: $productId, quantity: $quantity, variantName: $variantName) {
                  items { productId productName productImage variantName price quantity stock }
                  subtotal
                  itemCount
                }
              }
            `,
            { productId: item.productId, quantity: item.quantity, variantName: item.variantName },
          )
        } catch {
          // Some items may fail (out of stock, etc.) — continue
        }
      }

      // Clear localStorage and refresh from server
      this._clearLocal()
      await this.fetchCart()
    },
  },
})
