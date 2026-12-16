import * as React from 'react'
import { cn } from '../../lib/utils'

export interface TextareaProps extends React.TextareaHTMLAttributes<HTMLTextAreaElement> {}

const Textarea = React.forwardRef<HTMLTextAreaElement, TextareaProps>(
  ({ className, disabled, readOnly, ...props }, ref) => {
    return (
      <textarea
        disabled={disabled}
        readOnly={readOnly}
        className={cn(
          'field resize-y min-h-[100px]',
          disabled && 'field:disabled',
          readOnly && 'field:read-only',
          className,
        )}
        ref={ref}
        {...props}
      />
    )
  },
)
Textarea.displayName = 'Textarea'

export { Textarea }
