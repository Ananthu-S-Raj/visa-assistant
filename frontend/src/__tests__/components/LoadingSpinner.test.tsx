import { describe, it, expect } from 'vitest'
import { render } from '@testing-library/react'
import LoadingSpinner from '../../components/LoadingSpinner'

describe('LoadingSpinner', () => {
  it('renders without crashing', () => {
    const { container } = render(<LoadingSpinner />)
    expect(container.firstChild).toBeTruthy()
  })

  it('applies small size class', () => {
    const { container } = render(<LoadingSpinner size="sm" />)
    const spinner = container.querySelector('.animate-spin')
    expect(spinner?.className).toContain('h-4')
  })

  it('applies medium size class by default', () => {
    const { container } = render(<LoadingSpinner />)
    const spinner = container.querySelector('.animate-spin')
    expect(spinner?.className).toContain('h-8')
  })

  it('applies large size class', () => {
    const { container } = render(<LoadingSpinner size="lg" />)
    const spinner = container.querySelector('.animate-spin')
    expect(spinner?.className).toContain('h-12')
  })

  it('applies custom className', () => {
    const { container } = render(<LoadingSpinner className="mt-4" />)
    expect(container.firstChild).toHaveClass('mt-4')
  })
})
