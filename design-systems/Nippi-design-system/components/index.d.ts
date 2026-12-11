import type * as React from 'react';

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  /** primary = main action (one per view), secondary = cyan outline, ghost = low emphasis, danger = destructive */
  variant?: 'primary' | 'secondary' | 'ghost' | 'danger';
  size?: 'sm' | 'md' | 'lg';
}
export declare function Button(props: ButtonProps): React.ReactElement;

export interface CardProps extends React.HTMLAttributes<HTMLElement> {
  eyebrow?: React.ReactNode;
  title?: React.ReactNode;
  /** Violet edge and glow. One per page. */
  featured?: boolean;
  actions?: React.ReactNode;
}
export declare function Card(props: CardProps): React.ReactElement;

export interface BadgeProps {
  tone?: 'violet' | 'cyan' | 'magenta' | 'success' | 'warning' | 'danger';
  children?: React.ReactNode;
  className?: string;
}
export declare function Badge(props: BadgeProps): React.ReactElement;

export interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: React.ReactNode;
  hint?: React.ReactNode;
  /** Shown instead of the hint; marks the input invalid. */
  error?: React.ReactNode;
}
export declare function Input(props: InputProps): React.ReactElement;

declare global {
  interface Window { Nippi: { Button: typeof Button; Card: typeof Card; Badge: typeof Badge; Input: typeof Input } }
}
