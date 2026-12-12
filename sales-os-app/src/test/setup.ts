// Runs before every automatic check (`npm test`): adds DOM matchers such as
// toBeInTheDocument(), and cleans the simulated page between checks.
import '@testing-library/jest-dom/vitest'
import { afterEach } from 'vitest'
import { cleanup } from '@testing-library/react'

afterEach(() => {
  cleanup()
})
