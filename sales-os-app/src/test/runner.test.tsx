// Starter check (Date Format Sweep plan D8, step 1): proves the test tool runs
// and can draw a React component in the simulated page. Real date checks
// arrive in steps 2-3 of the plan.
import { describe, expect, it } from 'vitest'
import { render, screen } from '@testing-library/react'

describe('test tool', () => {
  it('draws a component and reads its text', () => {
    render(<p>12 Dec 2026</p>)
    expect(screen.getByText('12 Dec 2026')).toBeInTheDocument()
  })
})
