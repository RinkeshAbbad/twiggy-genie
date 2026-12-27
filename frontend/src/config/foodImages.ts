const cuisineImages: Record<string, string> = {
  'North Indian': '/images/cuisines/north-indian.webp',
  'South Indian': '/images/cuisines/south-indian.webp',
  'Chinese': '/images/cuisines/chinese.webp',
  'Street Food': '/images/cuisines/street-food.webp',
  'Desserts': '/images/cuisines/desserts.webp',
}

export function getCuisineImage(cuisine: string) {
  return cuisineImages[cuisine] || null
}

export function getDishImage(
  dishName: string,
  cuisine: string
) {
  const name = dishName
    .replace(/\([^)]*\)/g, '')
    .replace(/\b(small|medium|regular|large|special|combo)\b/gi, '')
    .trim()
    .toLowerCase()
    .replace(/\s+/g, '-')

  return {
    primary: `/images/dishes/${name}.webp`,
    fallback: getCuisineImage(cuisine),
  }
}
