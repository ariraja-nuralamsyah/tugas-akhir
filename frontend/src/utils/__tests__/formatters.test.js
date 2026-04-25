import { describe, it, expect } from 'vitest'
import { formatCurrency, formatDate, formatNumber } from '../formatters'

describe('formatCurrency', () => {
  it('formats number as Indonesian Rupiah', () => {
    const result = formatCurrency(1000000)
    expect(result).toContain('1.000.000')
    expect(result).toContain('Rp')
  })

  it('formats zero correctly', () => {
    const result = formatCurrency(0)
    expect(result).toContain('0')
    expect(result).toContain('Rp')
  })

  it('formats negative numbers', () => {
    const result = formatCurrency(-500000)
    expect(result).toContain('500.000')
  })

  it('formats decimal numbers', () => {
    const result = formatCurrency(1500.50)
    expect(result).toContain('1.5')
  })

  it('handles large numbers', () => {
    const result = formatCurrency(1000000000)
    expect(result).toContain('1.000.000.000')
  })

  it('handles null and undefined', () => {
    expect(formatCurrency(null)).toContain('0')
    expect(formatCurrency(undefined)).toContain('0')
  })
})

describe('formatDate', () => {
  it('formats date string correctly', () => {
    const date = '2025-01-15T10:00:00'
    const formatted = formatDate(date)
    expect(formatted).toContain('15')
    expect(formatted).toContain('Jan')
    expect(formatted).toContain('2025')
  })

  it('formats Date object correctly', () => {
    const date = new Date('2025-01-15')
    const formatted = formatDate(date)
    expect(formatted).toContain('15')
  })

  it('handles invalid date', () => {
    expect(formatDate('invalid')).toBe('-')
  })

  it('handles null or undefined', () => {
    expect(formatDate(null)).toBe('-')
    expect(formatDate(undefined)).toBe('-')
  })

  it('handles empty string', () => {
    expect(formatDate('')).toBe('-')
  })
})

describe('formatNumber', () => {
  it('formats number with thousand separators', () => {
    const result = formatNumber(1000)
    expect(result).toContain('1')
    expect(result).toContain('000')
  })

  it('formats zero', () => {
    expect(formatNumber(0)).toBe('0')
  })

  it('formats decimal numbers', () => {
    const result = formatNumber(1234.56)
    expect(result).toContain('1')
    expect(result).toContain('234')
  })

  it('handles negative numbers', () => {
    const result = formatNumber(-1000)
    expect(result).toContain('1')
    expect(result).toContain('000')
  })

  it('handles null and undefined', () => {
    expect(formatNumber(null)).toBe('0')
    expect(formatNumber(undefined)).toBe('0')
  })
})
