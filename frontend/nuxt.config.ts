// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  compatibilityDate: '2025-07-15',

  devtools: { enabled: true },

  modules: [
    '@nuxt/ui',
    '@pinia/nuxt',
  ],

  devServer: {
    port: 3100,
  },

  runtimeConfig: {
    public: {
      apiBase: 'http://localhost:8000',
      graphqlUrl: 'http://localhost:8000/graphql',
      stripePublicKey: '',
    },
  },

  css: ['../assets/css/main.css'],
})
