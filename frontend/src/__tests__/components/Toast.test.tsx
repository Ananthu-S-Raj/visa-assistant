import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'
import { render, screen, act } from '@testing-library/react'
import { ToastProvider, useToast } from '../../components/Toast'

function TestComponent() {
  const { toasts, addToast, removeToast } = useToast()
  return (
    <div>
      <span data-testid="count">{toasts.length}</span>
      <button onClick={() => addToast('success', 'It worked!')}>Add Success</button>
      <button onClick={() => addToast('error', 'Something failed')}>Add Error</button>
      {toasts.map((t) => (
        <div key={t.id} data-testid={t.id}>
          <span data-testid={`${t.id}-msg`}>{t.message}</span>
          <button onClick={() => removeToast(t.id)}>Remove</button>
        </div>
      ))}
    </div>
  )
}

describe('Toast', () => {
  beforeEach(() => {
    vi.useFakeTimers()
  })
  afterEach(() => {
    vi.useRealTimers()
  })

  it('provides toast context', () => {
    render(
      <ToastProvider>
        <TestComponent />
      </ToastProvider>,
    )
    expect(screen.getByTestId('count')).toHaveTextContent('0')
  })

  it('adds a toast', () => {
    render(
      <ToastProvider>
        <TestComponent />
      </ToastProvider>,
    )
    act(() => {
      screen.getByText('Add Success').click()
    })
    expect(screen.getByTestId('count')).toHaveTextContent('1')
    expect(screen.getByTestId('toast-1-msg')).toHaveTextContent('It worked!')
  })

  it('removes a toast', () => {
    render(
      <ToastProvider>
        <TestComponent />
      </ToastProvider>,
    )
    act(() => {
      screen.getByText('Add Error').click()
    })
    expect(screen.getByTestId('count')).toHaveTextContent('1')

    act(() => {
      screen.getByText('Remove').click()
    })
    expect(screen.getByTestId('count')).toHaveTextContent('0')
  })

  it('auto-removes toast after duration', () => {
    render(
      <ToastProvider>
        <TestComponent />
      </ToastProvider>,
    )
    act(() => {
      screen.getByText('Add Success').click()
    })
    expect(screen.getByTestId('count')).toHaveTextContent('1')

    act(() => {
      vi.advanceTimersByTime(5000)
    })
    expect(screen.getByTestId('count')).toHaveTextContent('0')
  })

  it('useToast throws outside provider', () => {
    const consoleSpy = vi.spyOn(console, 'error').mockImplementation(() => {})
    function BadComponent() {
      useToast()
      return null
    }
    expect(() => render(<BadComponent />)).toThrow('useToast must be used within a ToastProvider')
    consoleSpy.mockRestore()
  })
})
