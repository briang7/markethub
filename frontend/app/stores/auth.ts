import { defineStore } from 'pinia'

export interface AuthUser {
  id: string
  email: string
  firstName: string
  lastName: string
  role: string
  avatar: string
  phone: string
}

interface AuthState {
  user: AuthUser | null
  accessToken: string | null
  refreshToken: string | null
  loading: boolean
  error: string | null
}

interface TokenResponse {
  access_token: string
  refresh_token: string
  token_type: string
}

const TOKEN_STORAGE_KEY = 'mh_access_token'
const REFRESH_STORAGE_KEY = 'mh_refresh_token'

export const useAuthStore = defineStore('auth', {
  state: (): AuthState => ({
    user: null,
    accessToken: null,
    refreshToken: null,
    loading: false,
    error: null,
  }),

  getters: {
    isAuthenticated: (state): boolean => !!state.accessToken && !!state.user,
    fullName: (state): string => {
      if (!state.user) return ''
      return `${state.user.firstName} ${state.user.lastName}`.trim() || state.user.email
    },
    isSeller: (state): boolean => state.user?.role === 'seller',
    isAdmin: (state): boolean => state.user?.role === 'admin',
  },

  actions: {
    _getApiBase(): string {
      const config = useRuntimeConfig()
      return config.public.apiBase as string
    },

    _persistTokens() {
      if (import.meta.client) {
        if (this.accessToken) {
          localStorage.setItem(TOKEN_STORAGE_KEY, this.accessToken)
        } else {
          localStorage.removeItem(TOKEN_STORAGE_KEY)
        }
        if (this.refreshToken) {
          localStorage.setItem(REFRESH_STORAGE_KEY, this.refreshToken)
        } else {
          localStorage.removeItem(REFRESH_STORAGE_KEY)
        }
      }
    },

    _clearTokens() {
      this.accessToken = null
      this.refreshToken = null
      this.user = null
      if (import.meta.client) {
        localStorage.removeItem(TOKEN_STORAGE_KEY)
        localStorage.removeItem(REFRESH_STORAGE_KEY)
      }
    },

    async init() {
      if (!import.meta.client) return

      const storedAccess = localStorage.getItem(TOKEN_STORAGE_KEY)
      const storedRefresh = localStorage.getItem(REFRESH_STORAGE_KEY)

      if (storedAccess) {
        this.accessToken = storedAccess
        this.refreshToken = storedRefresh
        try {
          await this.fetchMe()
        } catch {
          // Token might be expired, try refreshing
          if (storedRefresh) {
            try {
              await this.refreshTokens()
              await this.fetchMe()
            } catch {
              this._clearTokens()
            }
          } else {
            this._clearTokens()
          }
        }
      }
    },

    async register(email: string, password: string, firstName: string, lastName: string) {
      this.loading = true
      this.error = null

      try {
        const response = await $fetch<TokenResponse>(`${this._getApiBase()}/auth/register`, {
          method: 'POST',
          body: {
            email,
            password,
            first_name: firstName,
            last_name: lastName,
          },
        })

        this.accessToken = response.access_token
        this.refreshToken = response.refresh_token
        this._persistTokens()

        await this.fetchMe()

        // Sync guest cart to server after registration
        const { useCartStore } = await import('./cart')
        const cartStore = useCartStore()
        await cartStore.syncGuestCart()
        await cartStore.fetchCart()
      } catch (err: any) {
        const message = err?.data?.detail || err?.message || 'Registration failed'
        this.error = message
        throw new Error(message)
      } finally {
        this.loading = false
      }
    },

    async login(email: string, password: string) {
      this.loading = true
      this.error = null

      try {
        const response = await $fetch<TokenResponse>(`${this._getApiBase()}/auth/login`, {
          method: 'POST',
          body: { email, password },
        })

        this.accessToken = response.access_token
        this.refreshToken = response.refresh_token
        this._persistTokens()

        await this.fetchMe()

        // Sync guest cart to server after login
        const { useCartStore } = await import('./cart')
        const cartStore = useCartStore()
        await cartStore.syncGuestCart()
        await cartStore.fetchCart()
      } catch (err: any) {
        const message = err?.data?.detail || err?.message || 'Invalid email or password'
        this.error = message
        throw new Error(message)
      } finally {
        this.loading = false
      }
    },

    async fetchMe() {
      if (!this.accessToken) return

      const config = useRuntimeConfig()
      const graphqlUrl = config.public.graphqlUrl as string

      const { data, errors } = await $fetch<{
        data: { me: AuthUser | null } | null
        errors?: Array<{ message: string }>
      }>(graphqlUrl, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${this.accessToken}`,
        },
        body: {
          query: `
            query Me {
              me {
                id
                email
                firstName
                lastName
                role
                avatar
                phone
              }
            }
          `,
        },
      })

      if (errors && errors.length > 0) {
        throw new Error(errors[0]!.message)
      }

      if (data?.me) {
        this.user = data.me
      } else {
        throw new Error('Not authenticated')
      }
    },

    async refreshTokens() {
      if (!this.refreshToken) {
        this._clearTokens()
        throw new Error('No refresh token')
      }

      try {
        const response = await $fetch<TokenResponse>(`${this._getApiBase()}/auth/refresh`, {
          method: 'POST',
          body: { refresh_token: this.refreshToken },
        })

        this.accessToken = response.access_token
        this.refreshToken = response.refresh_token
        this._persistTokens()
      } catch {
        this._clearTokens()
        throw new Error('Session expired')
      }
    },

    logout() {
      this._clearTokens()
      this.error = null
      navigateTo('/')
    },
  },
})
