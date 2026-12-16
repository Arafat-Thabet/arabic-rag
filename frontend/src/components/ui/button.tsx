import * as React from 'react'
import { Slot } from '@radix-ui/react-slot'
import { cn } from '../../lib/utils'

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'default' | 'destructive' | 'outline' | 'secondary' | 'ghost' | 'link'
  size?: 'default' | 'sm' | 'lg' | 'icon'
  asChild?: boolean
}

const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = 'default', size = 'default', asChild = false, children, disabled, ...props }, ref) => {
    const Comp = asChild ? Slot : 'button'
    return (
      <Comp
        className={cn(
          'btn',
          {
            'btn-primary': variant === 'default',
            'btn-destructive': variant === 'destructive',
            'btn-secondary': variant === 'outline' || variant === 'secondary',
            'btn-ghost': variant === 'ghost',
            'btn-sm': size === 'sm',
            'btn-lg': size === 'lg',
            'h-10 w-10': size === 'icon',
          },
          disabled && 'btn:disabled',
          className,
        )}
        ref={ref}
        disabled={disabled}
        {...props}
      >
        {children}
      </Comp>
    )
  },
)
Button.displayName = 'Button'

export { Button }
