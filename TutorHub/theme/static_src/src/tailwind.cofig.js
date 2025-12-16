/** @type {import('tailwindcss').Config} */
module.exports = {
    content: [
        /**
         * HTML templates inside your django apps
         */
        '../templates/**/*.html',
        '../../templates/**/*.html',
        '../../**/templates/**/*.html',
    ],
    theme: {
        extend: {
            colors: {
                // Add your custom colors here so the buttons show up!
                'school-green': '#2D5A27',
                'school-blue': '#1E40AF',
                'school-neutral': '#F3F4F6',
            },
        },
    },
    plugins: [
        require('@tailwindcss/forms'),
        require('@tailwindcss/typography'),
        require('@tailwindcss/aspect-ratio'),
    ],
}