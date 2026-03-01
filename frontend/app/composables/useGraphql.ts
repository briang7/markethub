import {
  useClient,
  useQuery as villusUseQuery,
  useMutation as villusUseMutation,
  defaultPlugins,
  definePlugin,
} from 'villus'
import { computed } from 'vue'

/**
 * Villus plugin that injects the Authorization header from localStorage.
 * Reading directly from localStorage avoids a circular dependency between
 * the Villus client setup and the Pinia auth store (which itself uses the
 * GraphQL endpoint via $fetch).
 */
const authPlugin = definePlugin(({ opContext }) => {
  if (import.meta.client) {
    const token = localStorage.getItem('mh_access_token')
    if (token) {
      opContext.headers['Authorization'] = `Bearer ${token}`
    }
  }
})

/**
 * Configures the Villus GraphQL client for the application.
 * Call this once in app.vue or a plugin to set up the client.
 *
 * Automatically attaches the Authorization header from the auth store
 * when the user is authenticated.
 */
export function useGraphqlClient() {
  const config = useRuntimeConfig()
  const graphqlUrl = config.public.graphqlUrl as string

  useClient({
    url: graphqlUrl,
    use: [authPlugin, ...defaultPlugins()],
  })
}

/**
 * Wrapper around Villus useQuery with standard defaults.
 *
 * @param query - GraphQL query string or TypedDocumentNode
 * @param variables - Reactive or plain variables object
 * @param options - Additional Villus query options
 */
export function useGraphqlQuery<TData = any, TVars = Record<string, any>>(
  query: string,
  variables?: TVars | Ref<TVars>,
  options?: {
    cachePolicy?: 'cache-and-network' | 'network-only' | 'cache-first' | 'cache-only'
    skip?: Ref<boolean> | boolean
  },
) {
  const resolvedVars = variables
    ? isRef(variables)
      ? variables
      : computed(() => variables as TVars)
    : undefined

  return villusUseQuery<TData>({
    query,
    variables: resolvedVars as any,
    cachePolicy: options?.cachePolicy ?? 'cache-and-network',
    paused: options?.skip
      ? isRef(options.skip)
        ? options.skip
        : computed(() => options.skip as boolean)
      : undefined,
  })
}

/**
 * Wrapper around Villus useMutation.
 *
 * @param mutation - GraphQL mutation string
 */
export function useGraphqlMutation<TData = any, TVars = Record<string, any>>(
  mutation: string,
) {
  return villusUseMutation<TData, TVars>(mutation)
}
