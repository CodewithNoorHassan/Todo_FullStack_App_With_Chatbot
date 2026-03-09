import { cn } from '@/lib/utils';
import * as React from 'react';

interface ScrollAreaProps extends React.HTMLAttributes<HTMLDivElement> {
  children: React.ReactNode;
  viewportProps?: React.HTMLAttributes<HTMLDivElement>;
}

const ScrollArea = React.forwardRef<HTMLDivElement, ScrollAreaProps>(
  ({ className, children, viewportProps, ...props }, ref) => (
    <div
      ref={ref}
      className={cn('relative overflow-hidden', className)}
      {...props}
    >
      <div
        className={cn(
          'h-full w-full rounded-[inherit]',
          'overflow-auto',
          '[&>div]:min-h-[100%] max-h-[100%]'
        )}
        {...viewportProps}
      >
        {children}
      </div>
      <ScrollBar />
    </div>
  )
);
ScrollArea.displayName = 'ScrollArea';

interface ScrollBarProps extends React.ComponentProps<'div'> {
  orientation?: 'vertical' | 'horizontal';
}

const ScrollBar = React.forwardRef<
  HTMLDivElement,
  ScrollBarProps
>(({ className, orientation = 'vertical', ...props }, ref) => (
  <div
    ref={ref}
    className={cn(
      'flex touch-none select-none transition-colors',
      orientation === 'vertical' &&
        'h-full w-2.5 border-l border-l-transparent p-[1px]',
      orientation === 'horizontal' &&
        'h-2.5 flex-col border-t border-t-transparent p-[1px]',
      className
    )}
    {...props}
  >
    <div className="flex-1 bg-border rounded-full" />
  </div>
));
ScrollBar.displayName = 'ScrollBar';

export { ScrollArea, ScrollBar };