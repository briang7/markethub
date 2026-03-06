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
      stripePublicKey: 'pk_test_51QeNIwLWmtn9wJoCipW3eqoGpIjEm0qepBEuSXOmpwTavirBOwk2iIWnChOvVwIU5hxZtw4gYnr7P1kYHOpv5TDi00AKbsoXX4',
    },
  },

  css: ['../assets/css/main.css'],

  nitro: {
    prerender: {
      failOnError: false,
    },
  },
})
