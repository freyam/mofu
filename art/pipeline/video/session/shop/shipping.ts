const FREE_FROM = 5000
const RATES = { NL: 395, DE: 695, US: 1495 } as const

export function shippingFor(goods: number, country: keyof typeof RATES): number {
  if (goods === 0 || goods >= FREE_FROM) return 0
  return RATES[country]
}
