import type { Cart, Coupon } from './cart'
import { shippingFor } from './shipping'

/** All prices are in cents. */
export function total(cart: Cart, coupon?: Coupon): number {
  const rate = coupon ? 1 - coupon.percent / 100 : 1

  let sum = 0
  for (const item of cart.items) {
    sum += Math.round(item.price * rate) * item.quantity
  }

  const goods = Math.round(sum * rate)
  return goods + shippingFor(goods, cart.country)
}

export function receipt(cart: Cart, coupon?: Coupon): string {
  const lines = cart.items.map(i => `${i.quantity} x ${i.name}`)
  return [...lines, `Total ${(total(cart, coupon) / 100).toFixed(2)}`].join('\n')
}
