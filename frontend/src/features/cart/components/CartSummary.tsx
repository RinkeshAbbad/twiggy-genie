import {
  ShoppingBag,
  Clock3,
  ShieldCheck,
  ShieldAlert,
  Minus,
  Plus,
  Trash2,
} from 'lucide-react'

import type { Cart } from '@/types/commerce'

interface Props {
  cart?: Cart
  busy?: boolean
  onQuantity?: (dishId: string, quantity: number) => void
}

export default function CartSummary({
  cart,
  busy = false,
  onQuantity,
}: Props) {
  return (
    <section className="rounded-2xl border border-outline bg-white p-5">

      <div className="mb-5 flex items-center justify-between">
        <h2 className="flex items-center gap-2 text-xl font-extrabold">
          <ShoppingBag size={21} />
          Your cart
        </h2>

        <span className="text-sm text-muted">
          {cart?.item_count ?? 0} items
        </span>
      </div>

      {!cart?.items.length ? (
        <p className="py-8 text-center text-sm text-muted">
          Your cart is empty.
        </p>
      ) : (
        <>
          <div className="divide-y divide-outline">
            {cart.items.map(item => (
              <div key={item.dish_id} className="space-y-3 py-4">

                <div className="flex justify-between gap-3">
                  <div>
                    <p className="font-bold">
                      {item.dish_name}
                    </p>

                    <p className="text-xs text-muted">
                      {item.restaurant_name}
                    </p>

                    <p className="mt-1 text-xs text-muted">
                      ₹{item.unit_price.toFixed(2)} each
                    </p>
                  </div>

                  <p className="font-bold">
                    ₹{item.subtotal.toFixed(2)}
                  </p>
                </div>

                {onQuantity ? (
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3 rounded-lg border border-outline px-3 py-2">

                      <button
                        aria-label="Decrease quantity"
                        disabled={busy}
                        onClick={() =>
                          onQuantity(item.dish_id, item.quantity - 1)
                        }
                      >
                        <Minus size={16} />
                      </button>

                      <span className="font-bold">
                        {item.quantity}
                      </span>

                      <button
                        aria-label="Increase quantity"
                        disabled={busy || item.quantity >= 50}
                        onClick={() =>
                          onQuantity(item.dish_id, item.quantity + 1)
                        }
                      >
                        <Plus size={16} />
                      </button>
                    </div>

                    <button
                      aria-label="Remove item"
                      disabled={busy}
                      onClick={() =>
                        onQuantity(item.dish_id, 0)
                      }
                      className="text-red-500"
                    >
                      <Trash2 size={17} />
                    </button>
                  </div>
                ) : (
                  <p className="text-xs text-muted">
                    Quantity: {item.quantity}
                  </p>
                )}
              </div>
            ))}
          </div>

          <div className="mt-4 space-y-3 border-t border-outline pt-4">

            <div className="flex items-center gap-2 text-sm text-muted">
              <Clock3 size={16} />
              Estimated delivery: {cart.eta_minutes} min
            </div>

            <div className={`flex items-center gap-2 text-sm font-semibold ${
              cart.guardian_passed
                ? 'text-green-700'
                : 'text-red-600'
            }`}>
              {cart.guardian_passed
                ? <ShieldCheck size={17} />
                : <ShieldAlert size={17} />}

              {cart.guardian_passed
                ? 'Guardian checks passed'
                : 'Guardian blocked checkout'}
            </div>

            {cart.violations.map(violation => (
              <p
                key={violation.dish_id}
                className="text-xs text-red-600"
              >
                {violation.reasons.join(', ')}
              </p>
            ))}

            {!cart.within_order_budget && (
              <p className="text-sm text-red-600">
                Cart exceeds your requested spending limit.
              </p>
            )}

            <div className="flex justify-between text-xl font-extrabold">
              <span>Total</span>
              <span>₹{cart.total.toFixed(2)}</span>
            </div>

          </div>
        </>
      )}
    </section>
  )
}
