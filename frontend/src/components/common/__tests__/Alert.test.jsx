import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import Alert from '../Alert'

describe('Alert Component', () => {
  it('renders alert with message', () => {
    render(<Alert message="Test alert message" />)
    expect(screen.getByText(/test alert message/i)).toBeInTheDocument()
  })

  it('renders success alert with correct styling', () => {
    const { container } = render(<Alert type="success" message="Success message" />)
    const alert = container.firstChild
    expect(alert).toHaveClass('bg-green-50', 'border-green-200')
  })

  it('renders error alert with correct styling', () => {
    const { container } = render(<Alert type="error" message="Error message" />)
    const alert = container.firstChild
