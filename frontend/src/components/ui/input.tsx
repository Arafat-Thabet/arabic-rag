import * as React from 'react'
import { cn } from '../../lib/utils'

export interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {}

const Input = React.forwardRef<HTMLInputElement, InputProps>(
  ({ className, type, disabled, readOnly, ...props }, ref) => {
    return (
      <input
        type={type}
        disabled={disabled}
        readOnly={readOnly}
        className={cn('field', disabled && 'field:disabled', readOnly && 'field:read-only', className)}
        ref={ref}
        {...props}
      />
    )
  },
)
Input.displayName = 'Input'

export { Input }
