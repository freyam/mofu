export type Item = { name: string; price: number; quantity: number }
export type Cart = { items: Item[]; country: 'NL' | 'DE' | 'US' }
export type Coupon = { code: string; percent: number }
