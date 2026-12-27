import { useEffect } from 'react'
import type { ReactNode } from 'react'
import {
  QueryClient,
  QueryClientProvider,
} from '@tanstack/react-query'
import { Toaster } from 'sonner'
import { useAuthStore } from '@/stores/authStore'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 30000,
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
})

export default function AppProviders({
  children,
}: {
  children: ReactNode
}) {
  const initialize = useAuthStore(s => s.initialize)

  useEffect(() => {
    void initialize()

    const handleUnauthorized = () => {
      useAuthStore.getState().logout()
      queryClient.clear()
    }

    window.addEventListener(
      'twiggy:unauthorized',
      handleUnauthorized
    )

    const unsubscribe = useAuthStore.subscribe(
      (state, previous) => {
        if (state.user?.id !== previous.user?.id) {
          queryClient.clear()
        }
      }
    )

    return () => {
      unsubscribe()

      window.removeEventListener(
        'twiggy:unauthorized',
        handleUnauthorized
      )
    }
  }, [initialize])

  return (
    <QueryClientProvider client={queryClient}>
      {children}

      <Toaster
        position="top-right"
        richColors
        closeButton
      />
    </QueryClientProvider>
  )
}
