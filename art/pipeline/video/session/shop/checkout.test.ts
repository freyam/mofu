import { describe, expect, test } from 'bun:test'
import type { Cart } from '../src/cart'
import { receipt, total } from '../src/checkout'
import { shippingFor } from '../src/shipping'

const cart = (price: number, quantity: number, country: Cart['country'] = 'NL'): Cart => ({ items: [{ name: 'tea', price, quantity }], country })

describe('total without a coupon', () => {
  for (const country of ['NL', 'DE', 'US'] as const) {
    for (const price of [100, 999, 2500, 4999]) {
      test(`${price} to ${country}`, () => expect(total(cart(price, 1, country))).toBe(price + shippingFor(price, country)))
    }
    for (const quantity of [2, 3, 5]) {
      test(`${quantity} of them to ${country}`, () => expect(total(cart(1000, quantity, country))).toBe(1000 * quantity + shippingFor(1000 * quantity, country)))
    }
  }
})

describe('shipping', () => {
  for (const country of ['NL', 'DE', 'US'] as const) {
    test(`free from 50.00 in ${country}`, () => expect(shippingFor(5000, country)).toBe(0))
    test(`paid under 50.00 in ${country}`, () => expect(shippingFor(4999, country)).toBeGreaterThan(0))
    test(`nothing to send to ${country}`, () => expect(shippingFor(0, country)).toBe(0))
  }
})

describe('checkout', () => {
  for (const percent of [10, 20, 25, 50]) {
    for (const price of [1000, 2000, 3000]) {
      test(`takes ${percent}% off ${price} once`, () => {
        const goods = price * (1 - percent / 100)
        expect(total(cart(price, 1), { code: 'TEA', percent })).toBe(goods + shippingFor(goods, 'NL'))
      })
    }
  }
  test('a coupon can make it free', () => expect(total(cart(1000, 1), { code: 'GIFT', percent: 100 })).toBe(0))
  test('no items, no costs', () => expect(total({ items: [], country: 'NL' })).toBe(0))
  test('prints a receipt', () => expect(receipt(cart(250, 2))).toBe('2 x tea\nTotal 8.95'))
  test('prints what the coupon took off', () => expect(receipt(cart(1000, 1), { code: 'TEA', percent: 10 })).toContain('12.95'))
  test('rounds once, at the end', () => expect(total(cart(335, 3), { code: 'TEA', percent: 15 })).toBe(854 + 395))
  test('ten small things with a coupon', () => expect(total(cart(5, 10), { code: 'TEA', percent: 10 })).toBe(45 + 395))
})
