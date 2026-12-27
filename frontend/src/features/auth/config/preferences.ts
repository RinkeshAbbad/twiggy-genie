import type { City, Diet } from '@/types/auth'

export const cities: City[] = [
  'Pune',
  'Mumbai',
  'Bengaluru',
  'Delhi',
  'Hyderabad',
  'Chennai',
]

export const diets: {
  value: Diet
  label: string
  emoji: string
  description: string
}[] = [
  {
    value: 'veg',
    label: 'Vegetarian',
    emoji: '🥬',
    description: 'Plant-based and dairy options',
  },
  {
    value: 'jain',
    label: 'Jain',
    emoji: '🌿',
    description: 'Catalogue-verified Jain-friendly dishes',
  },
  {
    value: 'eggetarian',
    label: 'Eggetarian',
    emoji: '🥚',
    description: 'Vegetarian food and eggs',
  },
  {
    value: 'nonveg',
    label: 'Non-vegetarian',
    emoji: '🍗',
    description: 'All dietary categories',
  },
]

export const allergens = [
  { value: 'peanut', label: 'Peanuts' },
  { value: 'tree_nut', label: 'Tree nuts' },
  { value: 'dairy', label: 'Dairy' },
  { value: 'gluten', label: 'Gluten' },
  { value: 'soy', label: 'Soy' },
  { value: 'shellfish', label: 'Shellfish' },
  { value: 'egg', label: 'Eggs' },
]
