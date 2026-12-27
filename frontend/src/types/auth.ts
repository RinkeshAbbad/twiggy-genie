export type Diet =
  | 'veg'
  | 'jain'
  | 'eggetarian'
  | 'nonveg'

export type City =
  | 'Pune'
  | 'Mumbai'
  | 'Bengaluru'
  | 'Delhi'
  | 'Hyderabad'
  | 'Chennai'

export interface User {
  onboarding_completed: boolean
  id: string
  name: string
  email: string
  city: City
  diet: Diet
  allergens: string[]
  budget: number
  address: string
  lat: number | null
  lng: number | null
}

export interface LoginRequest {
  email: string
  password: string
}

export interface SignupRequest extends LoginRequest {
  name: string
  city: City
  diet: Diet
  allergens: string[]
  budget: number
  address: string
}

export interface TokenResponse {
  token: string
  token_type: string
}


export type RegisterRequest = Pick<
  SignupRequest, 'name' | 'email' | 'password'
>

export type OnboardingRequest = Pick<
  User, 'city' | 'diet' | 'allergens' | 'budget' | 'address'
>
