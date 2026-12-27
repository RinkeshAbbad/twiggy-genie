import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { ArrowLeft, ShieldCheck, AlertTriangle } from 'lucide-react'
import { toast } from 'sonner'

import CartSummary from '@/features/cart/components/CartSummary'
import { useCart, useCartMutation } from '@/features/cart/hooks/useCart'
import { commerceService } from '@/features/cart/services/commerceService'
import { getErrorMessage } from '@/services/api'
import { useAuthStore } from '@/stores/authStore'

import type { OrderPreview } from '@/types/commerce'

export default function CartPage() {
  const cart = useCart()
  const update = useCartMutation()
  const client = useQueryClient()
  const navigate = useNavigate()
  const user = useAuthStore(s => s.user)

  const [preview, setPreview] = useState<OrderPreview | null>(null)
  const [secondId, setSecondId] = useState<string | null>(null)

  function clearPreview() {
    setPreview(null)
    setSecondId(null)
  }

  const previewMutation = useMutation({
    mutationFn: () => commerceService.preview(),

    onSuccess: result => {
      setSecondId(null)
      setPreview(result)
    },

    onError: error => {
      clearPreview()
      toast.error(getErrorMessage(error))
    },
  })

  const checkout = useMutation({
    mutationFn: commerceService.checkout,

    onSuccess: result => {
      if (result.status === 'SECOND_CONFIRMATION_REQUIRED') {
        if (!result.confirmation_id) {
          clearPreview()
          toast.error('Confirmation unavailable. Preview again.')
          return
        }

        setSecondId(result.confirmation_id)
        return
      }

      clearPreview()

      void client.invalidateQueries({ queryKey: ['cart'] })
      void client.invalidateQueries({ queryKey: ['orders'] })

      toast.success('Order placed successfully')
      navigate('/orders')
    },

    onError: error => {
      clearPreview()
      toast.error(getErrorMessage(error))
      void client.invalidateQueries({ queryKey: ['cart'] })
    },
  })

  const busy =
    update.isPending ||
    previewMutation.isPending ||
    checkout.isPending

  function changeQuantity(dishId: string, quantity: number) {
    clearPreview()

    update.mutate({
      dish_id: dishId,
      quantity: Math.max(0, quantity),
      operation: quantity <= 0 ? 'remove' : 'set',
    }, {
      onError: error => toast.error(getErrorMessage(error)),
    })
  }

  const ready = Boolean(
    cart.data?.items.length &&
    cart.data.guardian_passed &&
    cart.data.within_order_budget
  )

  return (
    <div className="mx-auto max-w-6xl space-y-6 px-4 py-8">

      <Link to="/" className="flex items-center gap-2 text-sm font-semibold text-brand-600">
        <ArrowLeft size={17} />
        Continue exploring
      </Link>

      <h1 className="text-4xl font-extrabold">
        Cart & checkout
      </h1>

      {cart.isLoading && <p>Loading your cart...</p>}

      {cart.isError && (
        <button onClick={() => void cart.refetch()}>
          Could not load cart. Retry
        </button>
      )}

      <div className="grid items-start gap-6 lg:grid-cols-2">

        <CartSummary
          cart={cart.data}
          busy={busy}
          onQuantity={changeQuantity}
        />

        <section className="space-y-5 rounded-2xl border border-outline bg-white p-6">

          <h2 className="text-xl font-extrabold">
            Review your order
          </h2>

          <div>
            <p className="text-xs text-muted">Deliver to</p>
            <p className="font-semibold">{user?.address || user?.city}</p>

            <Link to="/preferences" className="text-sm text-brand-600">
              Edit delivery preferences
            </Link>
          </div>

          {!preview ? (
            <button
              disabled={!ready || busy}
              onClick={() => previewMutation.mutate()}
              className="w-full rounded-xl bg-brand-500 px-5 py-3 font-bold text-white disabled:opacity-50"
            >
              {previewMutation.isPending
                ? 'Validating cart...'
                : 'Preview order'}
            </button>
          ) : (
            <div className="space-y-4">

              <div className="rounded-xl bg-green-50 p-4 text-green-800">
                <ShieldCheck size={22} />

                <p className="mt-2 font-bold">
                  Order preview generated
                </p>

                <p className="mt-1 text-sm">
                  Review your exact items before confirming.
                </p>
              </div>

              <CartSummary cart={preview.cart} />

              <p className="text-xs text-muted">
                Preview expires: {new Date(preview.expires_at).toLocaleTimeString()}
              </p>

              {preview.double_confirmation_required && (
                <div className="flex gap-2 rounded-xl bg-amber-50 p-4 text-sm text-amber-800">
                  <AlertTriangle size={19} />
                  Orders above ₹2,000 require two explicit confirmations.
                </div>
              )}

              <button
                disabled={busy}
                onClick={() =>
                  checkout.mutate(secondId ?? preview.confirmation_id)
                }
                className="w-full rounded-xl bg-brand-500 px-5 py-4 font-bold text-white disabled:opacity-50"
              >
                {checkout.isPending
                  ? 'Processing...'
                  : secondId
                    ? 'Confirm again and place order'
                    : preview.double_confirmation_required
                      ? 'Confirm order — step 1 of 2'
                      : 'Yes, place my order'}
              </button>

              <button
                disabled={busy}
                onClick={clearPreview}
                className="w-full text-sm text-muted"
              >
                Cancel preview
              </button>
            </div>
          )}

          <p className="text-xs text-muted">
            Demo commerce system. No real payment is collected.
          </p>
        </section>
      </div>
    </div>
  )
}
