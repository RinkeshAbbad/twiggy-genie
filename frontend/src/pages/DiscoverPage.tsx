import {
  adaptRestaurantMenu,
  filterRestaurantMenu,
} from '@/features/discovery/utils/restaurantMenu'
import { useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Search,
  MapPin,
  Sparkles,
  ArrowUpRight,
  ArrowRight,
  ShieldCheck,
  Clock3,
  Flame,
  Wallet,
  ShoppingBag,
  UtensilsCrossed,
  X,
} from 'lucide-react'
import { toast } from 'sonner'

import { useAuthStore } from '@/stores/authStore'
import {
  useRestaurants,
  useDishes,
  useCuisines,
  useRestaurantMenu,
  useRestaurantMenus,
} from '@/features/discovery/hooks/useCatalog'

import { useCart, useCartMutation } from '@/features/cart/hooks/useCart'
import RestaurantCard from '@/features/discovery/components/RestaurantCard'
import DishGroupCard from '@/features/discovery/components/DishGroupCard'
import { groupDishes, getRestaurantCovers } from '@/features/discovery/utils/catalogPresentation'
import FoodImage from '@/components/ui/FoodImage'
import { getCuisineImage } from '@/config/foodImages'
import { getErrorMessage } from '@/services/api'
import type { DiscoveryFilters } from '@/types/catalog'

export default function DiscoverPage() {
  const user = useAuthStore(s => s.user)

  const [search, setSearch] = useState('')
  const [query, setQuery] = useState('')
  const [cuisine, setCuisine] = useState<string>()
  const [fast, setFast] = useState(false)
  const [spicy, setSpicy] = useState(false)
  const [affordable, setAffordable] = useState(false)
  const [selectedRestaurant, setSelectedRestaurant] =
    useState<string>()

  const filters: DiscoveryFilters = {
    query: query || undefined,
    cuisine,
    max_eta: fast ? 30 : undefined,
    min_spice: spicy ? 3 : undefined,
    max_price: affordable ? 300 : undefined,
    limit: 50,
  }

  const restaurants = useRestaurants(cuisine)
  const dishes = useDishes(filters)

  const restaurantMenu = useRestaurantMenu(selectedRestaurant)

  const activeQuery = selectedRestaurant
    ? restaurantMenu
    : dishes

  const cuisines = useCuisines()

  const cart = useCart()
  const mutation = useCartMutation()

  const restaurantList = restaurants.data ?? []

  const visibleRestaurants = restaurantList.slice(0, 8)

  const restaurantMenus = useRestaurantMenus(
    visibleRestaurants.map(restaurant => restaurant.id)
  )

  const coverCandidates = [
    ...restaurantMenus.flatMap(result =>
      result.data ? adaptRestaurantMenu(result.data) : []
    ),
    ...(dishes.data ?? []),
  ]

  const restaurantCovers = getRestaurantCovers(
    visibleRestaurants,
    coverCandidates
  )

  const dishList = selectedRestaurant
    ? restaurantMenu.data
      ? filterRestaurantMenu(
          adaptRestaurantMenu(restaurantMenu.data),
          filters
        )
      : []
    : dishes.data ?? []

  const cuisineList: string[] = cuisines.data ?? []

  function addDish(dishId: string) {
    mutation.mutate(
      {
        dish_id: dishId,
        quantity: 1,
        operation: 'add',
      },
      {
        onSuccess: () => toast.success('Added to your cart'),
        onError: error => toast.error(getErrorMessage(error)),
      }
    )
  }

  function resetFilters() {
    setSearch('')
    setQuery('')
    setCuisine(undefined)
    setFast(false)
    setSpicy(false)
    setAffordable(false)
    setSelectedRestaurant(undefined)
  }

  function scrollToDishes() {
    document.getElementById('dishes')
      ?.scrollIntoView({ behavior: 'smooth' })
  }

  const quickFilters = [
    {
      label: 'Under ₹300',
      icon: Wallet,
      active: affordable,
      action: () => setAffordable(!affordable),
    },
    {
      label: 'Within 30 min',
      icon: Clock3,
      active: fast,
      action: () => setFast(!fast),
    },
    {
      label: 'Spicy food',
      icon: Flame,
      active: spicy,
      action: () => setSpicy(!spicy),
    },
  ]

  return (
    <div className="mx-auto max-w-[1440px] space-y-12 px-5 pb-28 pt-6 lg:px-12">

      {/* HERO */}
      <section className="relative overflow-hidden rounded-[32px] bg-[#FCE8D2]">
        <div className="grid items-center lg:grid-cols-[1.1fr_0.9fr]">

          <div className="relative z-10 space-y-6 p-7 sm:p-12 lg:p-16">

            <div className="inline-flex items-center gap-2 rounded-full bg-white/80 px-4 py-2 text-xs font-bold text-brand-600">
              <MapPin size={15} />
              Delivering in {user?.city}
            </div>

            <h1 className="max-w-xl text-5xl font-extrabold leading-[1.08] tracking-tight lg:text-6xl">
              Great food.
              <span className="block text-brand-600">
                Smarter choices.
              </span>
            </h1>

            <p className="max-w-lg text-base leading-relaxed text-muted">
              Discover food that fits your cravings, dietary
              preferences, delivery time and budget.
            </p>

            <form
              onSubmit={event => {
                event.preventDefault()
                setQuery(search.trim())
                setSelectedRestaurant(undefined)
                scrollToDishes()
              }}
              className="flex items-center gap-3 rounded-2xl border border-white bg-white p-2 shadow-sm"
            >
              <Search className="ml-3 shrink-0 text-muted" size={21} />

              <input
                value={search}
                onChange={event => setSearch(event.target.value)}
                placeholder="What are you craving?"
                className="min-w-0 flex-1 bg-transparent py-3 text-sm outline-none"
              />

              <button className="rounded-xl bg-brand-500 px-5 py-3 text-sm font-bold text-white hover:bg-brand-600">
                Search
              </button>
            </form>

            <div className="flex flex-wrap gap-4 text-xs font-semibold text-muted">
              <span className="flex items-center gap-1.5">
                <ShieldCheck size={16} className="text-guardian" />
                Preference-aware
              </span>
              <span className="flex items-center gap-1.5">
                <Sparkles size={16} className="text-brand-600" />
                AI-powered discovery
              </span>
            </div>

          </div>

          <FoodImage
            src="/images/hero/food-spread.webp"
            fallback={getCuisineImage('North Indian')}
            alt="Illustration of an Indian meal"
            className="hidden h-full min-h-[420px] lg:block"
          />

        </div>
      </section>

      {/* PRODUCT EXPERIENCES */}
      <section className="grid gap-4 md:grid-cols-3">

        <button
          onClick={scrollToDishes}
          className="relative overflow-hidden rounded-3xl bg-[#FFEBD8] p-6 text-left transition hover:-translate-y-1"
        >
          <UtensilsCrossed size={28} className="mb-5 text-brand-600" />
          <h2 className="text-2xl font-extrabold">Explore Food</h2>
          <p className="mt-2 text-sm text-muted">
            Find your next favourite meal.
          </p>
          <ArrowUpRight className="absolute right-5 top-5" />
        </button>

        <Link
          to="/genie"
          className="relative overflow-hidden rounded-3xl bg-[#EEE8FF] p-6 transition hover:-translate-y-1"
        >
          <Sparkles size={28} className="mb-5 text-violet-700" />
          <h2 className="text-2xl font-extrabold">Ask Genie</h2>
          <p className="mt-2 text-sm text-muted">
            Tell us what you want. Genie finds it.
          </p>
          <ArrowUpRight className="absolute right-5 top-5" />
        </Link>

        <Link
          to="/planner"
          className="relative overflow-hidden rounded-3xl bg-[#E5F0DE] p-6 transition hover:-translate-y-1"
        >
          <Wallet size={28} className="mb-5 text-guardian" />
          <h2 className="text-2xl font-extrabold">Meal Studio</h2>
          <p className="mt-2 text-sm text-muted">
            Build better meals within your budget.
          </p>
          <ArrowUpRight className="absolute right-5 top-5" />
        </Link>

      </section>

      {/* CUISINES */}
      <section>
        <h2 className="text-3xl font-extrabold tracking-tight">
          What's on your mind?
        </h2>

        <div className="mt-6 flex gap-6 overflow-x-auto pb-4">

          {cuisineList.map(name => (
            <button
              key={name}
              onClick={() => {
                setCuisine(cuisine === name ? undefined : name)
                setSelectedRestaurant(undefined)
              }}
              className="group flex w-28 shrink-0 flex-col items-center gap-3 sm:w-36"
            >
              <div className={`w-full overflow-hidden rounded-full border-4 transition ${
                cuisine === name
                  ? 'border-brand-500'
                  : 'border-transparent group-hover:border-brand-100'
              }`}>
                <FoodImage
                  src={getCuisineImage(name)}
                  alt={`${name} cuisine illustration`}
                  className="aspect-square"
                />
              </div>

              <span className="text-sm font-bold">{name}</span>
            </button>
          ))}

        </div>
      </section>

      {/* GUARDIAN */}
      <section className="flex flex-wrap items-center justify-between gap-4 rounded-3xl border border-green-200 bg-[#EDF4E9] p-6">

        <div className="flex items-center gap-4">
          <ShieldCheck size={36} className="shrink-0 text-guardian" />

          <div>
            <h2 className="font-extrabold text-guardian">
              Genie Guardian is active
            </h2>

            <p className="mt-1 text-sm text-muted">
              Filtering food using your recorded preferences
              and allergen restrictions.
            </p>

            <p className="mt-2 text-xs font-semibold text-guardian">
              {user?.diet.toUpperCase()} ·
              Budget preference ₹{user?.budget}
            </p>
          </div>
        </div>

        <Link
          to="/preferences"
          className="flex items-center gap-2 text-sm font-bold text-guardian"
        >
          Manage preferences <ArrowUpRight size={16} />
        </Link>

      </section>

      {/* RESTAURANTS */}
      <section>

        <div className="mb-6">
          <h2 className="text-3xl font-extrabold tracking-tight">
            Restaurants in {user?.city}
          </h2>
          <p className="mt-2 text-sm text-muted">
            {restaurantList.length} restaurants matching your preferences
          </p>
        </div>

        {restaurants.isLoading && (
          <p className="py-8 text-muted">Finding restaurants...</p>
        )}

        {restaurants.isError && (
          <p className="py-8 text-red-600">
            Could not load restaurants.
          </p>
        )}

        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
          {restaurantList.slice(0, 8).map(restaurant => (
            <RestaurantCard
              key={restaurant.id}
              restaurant={restaurant}
              coverDish={restaurantCovers[restaurant.id]}
              onSelect={id => {
                setSelectedRestaurant(id)
                scrollToDishes()
              }}
            />
          ))}
        </div>

      </section>

      {/* DISH DISCOVERY */}
      <section id="dishes" className="scroll-mt-28">

        <h2 className="text-3xl font-extrabold tracking-tight">
          {selectedRestaurant ? 'Restaurant menu' : 'Discover delicious dishes'}
        </h2>

        <div className="my-6 flex flex-wrap items-center gap-3">

          {quickFilters.map(filter => (
            <button
              key={filter.label}
              onClick={filter.action}
              className={`flex items-center gap-2 rounded-full border px-4 py-2.5 text-sm font-semibold transition ${
                filter.active
                  ? 'border-brand-500 bg-brand-50 text-brand-600'
                  : 'border-outline bg-white text-muted hover:border-brand-400'
              }`}
            >
              <filter.icon size={16} />
              {filter.label}
            </button>
          ))}

          <button
            onClick={resetFilters}
            className="flex items-center gap-1 text-sm text-muted"
          >
            <X size={16} /> Clear filters
          </button>

        </div>

        {selectedRestaurant && (
          <div className="mb-5 rounded-xl bg-brand-50 p-4 text-sm font-semibold">
            Showing dishes from {
              restaurantList.find(
                r => r.id === selectedRestaurant
              )?.name ?? 'selected restaurant'
            }
          </div>
        )}

        {activeQuery.isLoading && (
          <p className="py-12 text-center text-muted">
            Finding food for you...
          </p>
        )}

        {activeQuery.isError && (
          <p className="py-12 text-center text-red-600">
            Could not load dishes. Please try again.
          </p>
        )}

        {!activeQuery.isLoading && !activeQuery.isError &&
          dishList.length === 0 && (
          <div className="rounded-3xl border border-outline bg-white p-12 text-center">
            <UtensilsCrossed className="mx-auto mb-4 text-muted" size={36} />
            <h3 className="font-bold">No matching dishes</h3>
            <p className="mt-2 text-sm text-muted">
              Try changing your search or delivery filters.
            </p>
            <button
              onClick={resetFilters}
              className="mt-5 font-bold text-brand-600"
            >
              Reset filters
            </button>
          </div>
        )}

        <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
          {groupDishes(dishList).map(group => (
            <DishGroupCard
              key={group.id}
              group={group}
              onAdd={addDish}
              adding={mutation.isPending}
            />
          ))}
        </div>

      </section>

      {/* FLOATING CART */}
      {!!cart.data?.item_count && (
        <div className="fixed inset-x-4 bottom-5 z-40 mx-auto max-w-2xl">

          <Link
            to="/cart"
            className="flex items-center justify-between rounded-2xl bg-brand-500 px-6 py-4 text-white shadow-2xl hover:bg-brand-600"
          >
            <div className="flex items-center gap-4">
              <ShoppingBag size={25} />
              <div>
                <p className="font-bold">
                  {cart.data.item_count} items in cart
                </p>
                <p className="text-sm text-white/80">
                  ₹{cart.data.total.toFixed(2)}
                </p>
              </div>
            </div>

            <span className="flex items-center gap-2 font-bold">
              View cart <ArrowRight size={18} />
            </span>
          </Link>

        </div>
      )}

    </div>
  )
}
