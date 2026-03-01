import { createClient, defaultPlugins } from 'villus'

export default defineNuxtPlugin((nuxtApp) => {
  const config = useRuntimeConfig()

  const client = createClient({
    url: config.public.graphqlUrl as string,
    use: [
      ({ opContext }) => {
        const token = import.meta.client ? localStorage.getItem('mh_access_token') : null
        if (token) {
          opContext.headers = {
            ...opContext.headers,
            Authorization: `Bearer ${token}`,
          }
        }
      },
      ...defaultPlugins(),
    ],
  })

  nuxtApp.vueApp.use(client)
})
