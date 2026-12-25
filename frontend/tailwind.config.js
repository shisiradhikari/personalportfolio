import forms from '@tailwindcss/forms'

// Colours switch between light and dark through the variables in src/assets/main.css.
const color = (name) => `rgb(var(--${name}) / <alpha-value>)`

/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{vue,ts}'],
  theme: {
    extend: {
      colors: {
        primary: color('primary'),
        'on-primary': color('on-primary'),
        secondary: color('secondary'),
        error: color('error'),
        surface: color('surface'),
        'surface-lowest': color('surface-lowest'),
        'surface-low': color('surface-low'),
        'surface-container': color('surface-container'),
        'surface-high': color('surface-high'),
        'on-surface': color('on-surface'),
        'on-surface-variant': color('on-surface-variant'),
        'outline-variant': color('outline-variant'),
      },
      borderRadius: { sm: '4px', DEFAULT: '6px', md: '8px', lg: '12px' },
      spacing: {
        'gutter-xs': '4px',
        'gutter-sm': '8px',
        'gutter-md': '16px',
        'gutter-lg': '24px',
        'gutter-xl': '32px',
        section: '48px',
        'page-margin': '24px',
      },
      fontFamily: {
        sans: ['"Merriweather Sans"', 'sans-serif'],
        body: ['"Newsreader Variable"', 'Georgia', 'serif'],
        mono: ['"Source Code Pro"', 'monospace'],
      },
      fontSize: {
        'display-lg': ['42px', { lineHeight: '50px', letterSpacing: '-0.5px', fontWeight: '700' }],
        'display-lg-mobile': ['30px', { lineHeight: '38px', letterSpacing: '-0.25px', fontWeight: '700' }],
        'headline-lg': ['28px', { lineHeight: '36px', letterSpacing: '-0.25px', fontWeight: '700' }],
        'headline-md': ['22px', { lineHeight: '28px', fontWeight: '600' }],
        'title-lg': ['18px', { lineHeight: '26px', fontWeight: '600' }],
        'title-md': ['15px', { lineHeight: '22px', fontWeight: '600' }],
        'body-lg': ['19px', { lineHeight: '30px' }],
        'body-md': ['17px', { lineHeight: '28px' }],
        'body-sm': ['14px', { lineHeight: '22px' }],
        'label-lg': ['14px', { lineHeight: '20px', letterSpacing: '0.1px', fontWeight: '600' }],
        'label-md': ['12px', { lineHeight: '16px', letterSpacing: '0.2px', fontWeight: '600' }],
        'label-sm': ['12px', { lineHeight: '16px', letterSpacing: '0.2px', fontWeight: '500' }],
      },
      transitionDuration: { DEFAULT: '120ms' },
      transitionTimingFunction: { DEFAULT: 'ease-out' },
    },
  },
  plugins: [forms],
}
