import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { CheckCircle2, Package, Truck } from 'lucide-react'
import { toast } from 'sonner'

import { commerceService } from '@/features/cart/services/commerceService'
import { useAuthStore } from '@/stores/authStore'
import { getErrorMessage } from '@/services/api'

const stages = [
  'PLACED',
  'ACCEPTED',
  'PREPARING',
  'OUT_FOR_DELIVERY',
  'DELIVERED',
] as const

const labels = [
  'Placed',
  'Accepted',
  'Preparing',
  'On the way',
  'Delivered',
]

export default function OrdersPage() {
  const user = useAuthStore(s => s.user)
  const client = useQueryClient()

  const orders = useQuery({
    queryKey: ['orders', user?.id],
    queryFn: commerceService.getOrders,
    enabled: Boolean(user),
    refetchInterval: 3000,
  })

  const cancel = useMutation({
    mutationFn: commerceService.cancelOrder,

    onSuccess: () => {
      toast.success('Order cancelled')
      void client.invalidateQueries({ queryKey: ['orders'] })
    },

    onError: error => {
      toast.error(getErrorMessage(error))
      void client.invalidateQueries({ queryKey: ['orders'] })
    },
  })

  return (
    <div className="mx-auto max-w-5xl space-y-6 px-4 py-8">

      <div>
        <h1 className="text-4xl font-extrabold">
          My orders
        </h1>

        <p className="mt-2 text-sm text-muted">
          Track your orders as the delivery simulation progresses.
        </p>
      </div>

      {orders.isLoading && <p>Loading orders...</p>}

      {orders.isError && (
        <button onClick={() => void orders.refetch()}>
          Unable to load orders. Retry.
        </button>
      )}

      {orders.data?.length === 0 && (
        <section className="rounded-2xl border border-outline bg-white p-12 text-center">
          <Package className="mx-auto mb-4 text-muted" size={42} />

          <h2 className="text-xl font-bold">No orders yet</h2>

          <Link to="/" className="mt-4 inline-block text-brand-600">
            Explore food
          </Link>
        </section>
      )}

      {orders.data?.map(order => {
        const current = stages.findIndex(stage => stage === order.status)

        return (
          <article
            key={order.order_id}
            className="space-y-5 rounded-2xl border border-outline bg-white p-6"
          >

            <div className="flex flex-wrap items-start justify-between gap-4">
              <div>
                <p className="text-xs text-muted">
                  Order #{order.order_id.slice(0, 8)}
                </p>

                <p className="mt-1 font-bold">
                  {order.items[0]?.restaurant_name ?? 'Twiggy order'}
                </p>

                <p className="text-xs text-muted">
                  {new Date(order.created_at).toLocaleString()}
                </p>
              </div>

              <div className="text-right">
                <p className="text-xl font-extrabold">
                  ₹{order.total.toFixed(2)}
                </p>

                <p className="text-xs font-bold text-brand-600">
                  {order.status.replaceAll('_', ' ')}
                </p>
              </div>
            </div>

            {order.status !== 'CANCELLED' && (
              <div className="grid grid-cols-5 gap-2">
                {stages.map((stage, index) => (
                  <div key={stage} className="text-center">
                    <div className={`mx-auto mb-2 flex h-9 w-9 items-center justify-center rounded-full ${
                      index <= current
                        ? 'bg-green-100 text-green-700'
                        : 'bg-gray-100 text-gray-400'
                    }`}>
                      {index <= current
                        ? <CheckCircle2 size={19} />
                        : <Truck size={17} />}
                    </div>

                    <span className="text-xs">{labels[index]}</span>
                  </div>
                ))}
              </div>
            )}

            <div className="space-y-2 border-t border-outline pt-4">
              {order.items.map((item, index) => (
                <div
                  key={`${item.dish_id}-${index}`}
                  className="flex justify-between text-sm"
                >
                  <span>{item.dish_name} × {item.quantity}</span>
                  <span>₹{item.subtotal.toFixed(2)}</span>
                </div>
              ))}
            </div>

            <p className="text-sm text-muted">
              Delivery address: {order.delivery_address || 'Not specified'}
            </p>

            {order.can_cancel && (
              <button
                disabled={cancel.isPending}
                onClick={() => {
                  if (window.confirm('Cancel this order?')) {
                    cancel.mutate(order.order_id)
                  }
                }}
                className="rounded-lg border border-red-200 px-4 py-2 text-sm font-semibold text-red-600"
              >
                Cancel order
              </button>
            )}
          </article>
        )
      })}
    </div>
  )
}
