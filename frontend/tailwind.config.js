/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        surface: {
          DEFAULT: 'hsl(222 47% 9%)',
          raised: 'hsl(222 47% 12%)',
          border: 'hsl(222 47% 18%)',
        },
      },
      typography: {
        invert: {
          css: {
            '--tw-prose-body': 'rgb(203 213 225)',
            '--tw-prose-headings': 'rgb(248 250 252)',
            '--tw-prose-code': 'rgb(196 181 253)',
            '--tw-prose-pre-bg': 'rgb(15 23 42)',
          },
        },
      },
    },
  },
  plugins: [require('@tailwindcss/typography')],
}
