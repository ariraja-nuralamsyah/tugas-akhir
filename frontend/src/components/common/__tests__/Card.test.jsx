import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import Card from '../Card'

describe('Card Component', () => {
  it('renders card with children', () => {
    render(<Card>Card Content</Card>)
    expect(screen.getByText(/card content/i)).toBeInTheDocument()
  })

  it('renders card with title', () => {
    render(<Card title="Card Title">Content</Card>)
    expect(screen.getByText(/card title/i)).toBeInTheDocument()
    expect(screen.getByText(/content/i)).toBeInTheDocument()
  })

  it('renders card with subtitle', () => {
    render(<Card title="Title" subtitle="Subtitle">Content</Card>)
    expect(screen.getByText(/subtitle/i)).toBeInTheDocument()
  })

  it('applies custom className', () => {
    const { container } = render(<Card className="custom-class">Content</Card>)
    const card = container.firstChild
    expect(card).toHaveClass('custom-class')
  })

  it('renders with default styles', () => {
    const { container } = render(<Card>Content</Card>)
    const card = container.firstChild
    expect(card).toHaveClass('bg-white', 'rounded-lg', 'shadow-md')
  })
})
