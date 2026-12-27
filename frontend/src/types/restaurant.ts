export interface Dish {
  dish_id: string
  name: string
  price: number
  veg_type: string
  jain_friendly: boolean
  allergens: string[]
  spice_level: number
  rating: number
  prep_minutes: number
  eta_minutes?: number
  diet_compatible?: boolean
  allergen_conflicts?: string[]
  within_budget?: boolean
  compatible?: boolean
  can_order?: boolean
}

export interface Restaurant {
  restaurant_id: string
  name: string
  cuisine: string
  rating: number
  minimum_price: number
  estimated_delivery_minutes?: number
  eta_minutes?: number
  matching_dishes: Dish[]
  matching_dish_count?: number
}

export interface RestaurantSearchResponse {
  city: string
  diet: string
  allergens: string[]
  budget: number
  count: number
  restaurants: Restaurant[]
}

export interface RestaurantMenuResponse {
  restaurant_id: string
  restaurant_name: string
  city: string
  cuisine: string
  rating: number
  is_open: boolean
  distance_km: number
  budget: number
  total_dishes: number
  returned_dishes: number
  menu: Dish[]
}

export interface RestaurantFilters {
  query?: string
  cuisine?: string
  max_price?: number
  min_rating?: number
  max_eta?: number
  min_spice?: number
  limit?: number
}